import os
import ssl
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django

django.setup()

from django.contrib.auth import get_user_model
from django.db import close_old_connections, connection
from rest_framework.test import APIClient

from businesses.models import Business, BusinessMembership
from inventory.models import Product, StockMovement
from sales.models import Sale


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    require(
        os.getenv("RUN_TIDB_SALES_CHECK", "").lower() == "yes",
        "Set RUN_TIDB_SALES_CHECK=yes in backend/.env to confirm this database "
        "integration test may create and delete temporary records.",
    )
    require(
        connection.vendor == "mysql",
        "This check requires the MySQL backend; do not set the SQLite test override.",
    )
    tls_context = connection.settings_dict["OPTIONS"].get("ssl")
    require(
        isinstance(tls_context, ssl.SSLContext)
        and tls_context.verify_mode == ssl.CERT_REQUIRED
        and tls_context.check_hostname,
        "Configure DB_SSL=True and use a trusted CA bundle before running this check.",
    )

    connection.ensure_connection()
    require(
        isinstance(connection.connection._sock, ssl.SSLSocket),
        "The active MySQL connection is not using TLS.",
    )
    with connection.cursor() as cursor:
        cursor.execute("SELECT DATABASE()")
        database_name = cursor.fetchone()[0]
        cursor.execute("SHOW TABLES LIKE 'django_migrations'")
        require(
            cursor.fetchone() is not None,
            "Run manage.py migrate against this database before this integration check.",
        )

    User = get_user_model()
    suffix = uuid.uuid4().hex[:12]
    user = None
    business = None
    try:
        user = User.objects.create_user(
            username=f"tidb-sales-check-{suffix}",
            password=uuid.uuid4().hex,
        )
        business = Business.objects.create(name=f"TiDB sales check {suffix}")
        BusinessMembership.objects.create(
            business=business,
            user=user,
            role=BusinessMembership.OWNER,
        )
        product = Product.objects.create(
            business=business,
            name="Temporary concurrency check product",
            sku=f"TIDB-{suffix}",
            buying_price="1.00",
            selling_price="10.00",
            quantity=3,
        )

        client = APIClient()
        client.force_authenticate(user=user)
        rejected = client.post(
            "/api/sales/",
            {
                "items": [{"product_id": product.pk, "quantity": 4}],
                "payment_method": "cash",
                "amount_paid": "40.00",
            },
            format="json",
        )
        require(rejected.status_code == 400, "Oversell request was not rejected.")
        product.refresh_from_db()
        require(product.quantity == 3, "Rejected oversell changed product stock.")
        require(
            not Sale.objects.filter(business=business).exists(),
            "Rejected oversell created a sale record.",
        )
        require(
            not StockMovement.objects.filter(
                business=business,
                movement_type=StockMovement.SALE,
            ).exists(),
            "Rejected oversell wrote a sale stock movement.",
        )

        barrier = threading.Barrier(2)

        def place_concurrent_sale():
            close_old_connections()
            try:
                concurrent_user = User.objects.get(pk=user.pk)
                concurrent_client = APIClient()
                concurrent_client.force_authenticate(user=concurrent_user)
                barrier.wait(timeout=30)
                response = concurrent_client.post(
                    "/api/sales/",
                    {
                        "items": [{"product_id": product.pk, "quantity": 2}],
                        "payment_method": "cash",
                        "amount_paid": "20.00",
                    },
                    format="json",
                )
                return response.status_code
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as executor:
            statuses = list(executor.map(lambda _: place_concurrent_sale(), range(2)))

        require(
            sorted(statuses) == [201, 400],
            f"Expected one concurrent sale success and one rejection; got {statuses}.",
        )
        product.refresh_from_db()
        require(product.quantity == 1, "Concurrent sales left an incorrect stock count.")
        require(
            Sale.objects.filter(business=business).count() == 1,
            "Concurrent sales created an unexpected number of sales.",
        )
        require(
            StockMovement.objects.filter(
                business=business,
                movement_type=StockMovement.SALE,
            ).count()
            == 1,
            "Concurrent sales wrote an unexpected number of stock movements.",
        )
        print(
            "PASS: TLS verified; oversell rejected; simultaneous sales yielded "
            "one success and one rejection; stock and ledger are consistent. "
            f"Database: {database_name}."
        )
    finally:
        close_old_connections()
        if business is not None:
            business.delete()
        if user is not None:
            user.delete()
        connection.close()


if __name__ == "__main__":
    main()
