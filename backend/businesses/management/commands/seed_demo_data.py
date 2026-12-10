from datetime import datetime, time, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from businesses.models import Business, BusinessMembership
from customers.models import Customer
from expenses.models import Expense
from inventory.models import Product, StockMovement
from sales.models import Sale, SaleItem
from suppliers.models import Purchase, PurchaseItem, Supplier


PRODUCTS = [
    ("Pembe maize flour 2kg", "GRC-001", "Grains", "145.00", "185.00", 54, 8),
    ("Pishori rice 2kg", "GRC-002", "Grains", "320.00", "395.00", 48, 8),
    ("Green grams 1kg", "GRC-003", "Grains", "170.00", "225.00", 42, 7),
    ("Red kidney beans 1kg", "GRC-004", "Grains", "155.00", "205.00", 46, 7),
    ("Wheat flour 2kg", "GRC-005", "Grains", "150.00", "195.00", 51, 8),
    ("African tea leaves 500g", "DRK-001", "Beverages", "280.00", "360.00", 38, 9),
    ("Kenyan coffee 250g", "DRK-002", "Beverages", "310.00", "420.00", 35, 7),
    ("White sugar 2kg", "DRK-003", "Beverages", "280.00", "345.00", 49, 8),
    ("UHT milk 1L", "DRK-004", "Beverages", "105.00", "135.00", 65, 12),
    ("Cooking oil 1L", "KIT-001", "Kitchen", "250.00", "325.00", 43, 8),
    ("Iodised table salt 1kg", "KIT-002", "Kitchen", "45.00", "65.00", 58, 10),
    ("Tomato paste 400g", "KIT-003", "Kitchen", "95.00", "135.00", 41, 7),
    ("Sliced bread 800g", "BAK-001", "Bakery", "65.00", "85.00", 36, 10),
    ("Tray of eggs", "BAK-002", "Bakery", "390.00", "480.00", 28, 8),
    ("Laundry detergent 1kg", "HOM-001", "Household", "185.00", "245.00", 39, 8),
    ("Dishwashing liquid 750ml", "HOM-002", "Household", "125.00", "175.00", 34, 7),
    ("Bathing soap 3-pack", "PER-001", "Personal care", "150.00", "210.00", 44, 8),
    ("Toothpaste 150ml", "PER-002", "Personal care", "135.00", "190.00", 37, 7),
    ("Toilet tissue 10-pack", "HOM-003", "Household", "260.00", "340.00", 46, 9),
    ("Bottled water 1.5L", "DRK-005", "Beverages", "45.00", "70.00", 60, 12),
]

CUSTOMERS = [
    ("Amina Wanjiku", "amina.wanjiku@example.test", "0711000101", "Kilimani"),
    ("Brian Otieno", "brian.otieno@example.test", "0711000102", "South B"),
    ("Cynthia Njeri", "cynthia.njeri@example.test", "0711000103", "Lavington"),
    ("David Kiptoo", "david.kiptoo@example.test", "0711000104", "Westlands"),
    ("Esther Muthoni", "esther.muthoni@example.test", "0711000105", "Ngara"),
    ("Farah Hassan", "farah.hassan@example.test", "0711000106", "Eastleigh"),
    ("George Mwangi", "george.mwangi@example.test", "0711000107", "Kasarani"),
    ("Hellen Achieng", "hellen.achieng@example.test", "0711000108", "Rongai"),
    ("Ian Mutua", "ian.mutua@example.test", "0711000109", "Embakasi"),
    ("Jane Wambui", "jane.wambui@example.test", "0711000110", "Lang'ata"),
    ("Kelvin Barasa", "kelvin.barasa@example.test", "0711000111", "Kawangware"),
    ("Lydia Chebet", "lydia.chebet@example.test", "0711000112", "Parklands"),
]

SUPPLIERS = [
    ("Nairobi Grain Wholesalers", "Pangani, Nairobi", "0712000201"),
    ("Rift Valley Fresh Foods", "Industrial Area, Nairobi", "0712000202"),
    ("Highlands Beverage Distributors", "Ngara, Nairobi", "0712000203"),
    ("Umoja Household Supplies", "Eastleigh, Nairobi", "0712000204"),
]

EXPENSES = [
    ("Daily market transport", "transport", "850.00", "cash"),
    ("Shop electricity token", "electricity", "1850.00", "mpesa_manual"),
    ("Staff lunch and tea", "other", "620.00", "cash"),
    ("Water delivery", "water", "950.00", "mpesa_manual"),
    ("Internet bundle", "internet", "1200.00", "mpesa_manual"),
    ("Market delivery fuel", "transport", "1450.00", "cash"),
    ("Cleaning supplies", "maintenance", "780.00", "cash"),
    ("Weekend casual wages", "salaries", "3200.00", "mpesa_manual"),
    ("Produce market transport", "transport", "1050.00", "cash"),
    ("Shop repairs", "maintenance", "2100.00", "mpesa_manual"),
    ("Wholesale dry goods", "stock_purchases", "4600.00", "cash"),
    ("Water and sanitation", "water", "700.00", "cash"),
    ("Staff wages", "salaries", "5200.00", "mpesa_manual"),
    ("Power tokens", "electricity", "1600.00", "mpesa_manual"),
]


def local_timestamp(day, hour):
    return timezone.make_aware(
        datetime.combine(day, time(hour=hour, minute=15)),
        timezone.get_current_timezone(),
    )


class Command(BaseCommand):
    help = "Seed a dedicated empty business with fictional Kenyan demo records."

    def add_arguments(self, parser):
        parser.add_argument(
            "--username",
            required=True,
            help="Existing account to own the demo business.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        username = options["username"]
        User = get_user_model()
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist as error:
            raise CommandError(
                f"Account '{username}' was not found. Register the account first."
            ) from error

        memberships = list(
            BusinessMembership.objects.filter(user=user)
            .select_related("business")
            .order_by("business_id")
        )
        if len(memberships) > 1:
            raise CommandError("Choose an account with exactly one business.")
        if memberships and memberships[0].role != BusinessMembership.OWNER:
            raise CommandError("The selected account must own its business.")

        if memberships:
            business = memberships[0].business
        else:
            business = Business.objects.create(
                name="Kijani Fresh Mart",
                industry="Grocery retail",
                email="hello@kijanifresh.example",
                phone="+254700000100",
                address="Ngara, Nairobi, Kenya",
                description="Neighbourhood grocery and household essentials shop.",
            )
            BusinessMembership.objects.create(
                business=business,
                user=user,
                role=BusinessMembership.OWNER,
            )

        self.ensure_business_is_empty(business)
        products = self.create_products(business, user)
        customers = self.create_customers(business)
        suppliers = self.create_suppliers(business)
        self.create_purchases(business, user, suppliers, products)
        self.create_sales(business, user, customers, products)
        self.create_expenses(business, user)
        self.create_stock_alerts(business, user, products)

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {business.name}: {len(products)} products, "
                f"{len(customers)} customers, {len(suppliers)} suppliers, "
                "21 sales, 14 expenses, and 4 purchases."
            )
        )

    @staticmethod
    def ensure_business_is_empty(business):
        existing_data = (
            Product.objects.filter(business=business).exists()
            or Customer.objects.filter(business=business).exists()
            or Supplier.objects.filter(business=business).exists()
            or Sale.objects.filter(business=business).exists()
            or Expense.objects.filter(business=business).exists()
            or Purchase.objects.filter(business=business).exists()
            or StockMovement.objects.filter(business=business).exists()
        )
        if existing_data:
            raise CommandError(
                "The selected business already has records. Seed a separate empty "
                "demo business; this command never overwrites existing data."
            )

    @staticmethod
    def create_products(business, user):
        products = []
        for name, sku, category, buying, selling, quantity, minimum_stock in PRODUCTS:
            product = Product.objects.create(
                business=business,
                name=name,
                sku=sku,
                category=category,
                description=f"Demo stock item in the {category.lower()} category.",
                buying_price=Decimal(buying),
                selling_price=Decimal(selling),
                quantity=quantity,
                minimum_stock=minimum_stock,
                created_by=user,
            )
            StockMovement.objects.create(
                business=business,
                product=product,
                product_name=product.name,
                product_sku=product.sku,
                movement_type=StockMovement.OPENING,
                quantity_change=quantity,
                quantity_after=quantity,
                note="Opening stock for demo data",
                recorded_by=user,
            )
            products.append(product)
        return products

    @staticmethod
    def create_customers(business):
        customers = []
        for name, email, phone, area in CUSTOMERS:
            customers.append(
                Customer.objects.create(
                    business=business,
                    full_name=name,
                    email=email,
                    phone=phone,
                    address=f"{area}, Nairobi",
                )
            )
        return customers

    @staticmethod
    def create_suppliers(business):
        suppliers = []
        for name, address, phone in SUPPLIERS:
            suppliers.append(
                Supplier.objects.create(
                    business=business,
                    name=name,
                    contact_person="Demo account manager",
                    phone=phone,
                    email=f"orders@{name.lower().replace(' ', '')}.example",
                    address=address,
                    notes="Fictional supplier for demonstration.",
                )
            )
        return suppliers

    @staticmethod
    def create_purchases(business, user, suppliers, products):
        today = timezone.localdate()
        for purchase_index, supplier in enumerate(suppliers):
            purchase_date = today - timedelta(days=6 - purchase_index * 2)
            purchase_items = []
            total = Decimal("0.00")
            for product in products[purchase_index * 2 : purchase_index * 2 + 2]:
                quantity = 8 + purchase_index
                unit_cost = product.buying_price + Decimal("5.00")
                line_total = unit_cost * quantity
                purchase_items.append((product, quantity, unit_cost, line_total))
                total += line_total

            amount_paid = (
                total
                if purchase_index % 2 == 0
                else (total * Decimal("0.60")).quantize(Decimal("0.01"))
            )
            due = total - amount_paid
            purchase = Purchase.objects.create(
                business=business,
                supplier=supplier,
                recorded_by=user,
                total_amount=total,
                amount_paid=amount_paid,
                payment_method=(
                    Purchase.BANK_TRANSFER
                    if due == 0
                    else Purchase.CREDIT
                ),
                payment_status=(
                    Purchase.PAID
                    if due == 0
                    else Purchase.PARTIALLY_PAID
                    if amount_paid > 0
                    else Purchase.UNPAID
                ),
                date=purchase_date,
            )
            for product, quantity, unit_cost, line_total in purchase_items:
                product.quantity += quantity
                product.buying_price = unit_cost
                product.save(update_fields=["quantity", "buying_price", "updated_at"])
                PurchaseItem.objects.create(
                    purchase=purchase,
                    product=product,
                    product_name=product.name,
                    product_sku=product.sku,
                    quantity=quantity,
                    unit_cost=unit_cost,
                    line_total=line_total,
                )
                movement = StockMovement.objects.create(
                    business=business,
                    product=product,
                    product_name=product.name,
                    product_sku=product.sku,
                    movement_type=StockMovement.PURCHASE,
                    quantity_change=quantity,
                    quantity_after=product.quantity,
                    note=f"Demo purchase {purchase.purchase_number}",
                    recorded_by=user,
                )
                StockMovement.objects.filter(pk=movement.pk).update(
                    created_at=local_timestamp(purchase_date, 10)
                )
            if due:
                supplier.outstanding_balance += due
                supplier.save(update_fields=["outstanding_balance", "updated_at"])

    @staticmethod
    def create_sales(business, user, customers, products):
        today = timezone.localdate()
        methods = [Sale.CASH, Sale.MPESA_MANUAL, Sale.CREDIT]
        sale_sequence = 0
        for day_offset in range(6, -1, -1):
            sale_date = today - timedelta(days=day_offset)
            for sale_of_day in range(3):
                method = methods[sale_sequence % len(methods)]
                product_indexes = [
                    (sale_sequence * 3) % len(products),
                    (sale_sequence * 3 + 7) % len(products),
                ]
                line_data = []
                total = Decimal("0.00")
                for line_number, product_index in enumerate(product_indexes):
                    product = products[product_index]
                    quantity = 1 + (sale_sequence + line_number) % 2
                    if product.quantity < quantity:
                        raise CommandError(
                            f"Not enough demo stock for {product.name}."
                        )
                    line_total = product.selling_price * quantity
                    line_data.append((product, quantity, line_total))
                    total += line_total

                customer = (
                    customers[sale_sequence % 4]
                    if method == Sale.CREDIT
                    else None
                )
                amount_paid = (
                    total
                    if method != Sale.CREDIT
                    else (total * Decimal("0.35")).quantize(Decimal("0.01"))
                )
                balance_due = total - amount_paid
                sale = Sale.objects.create(
                    business=business,
                    customer=customer,
                    customer_name=customer.full_name if customer else "Walk-in",
                    recorded_by=user,
                    total_amount=total,
                    amount_paid=amount_paid,
                    payment_method=method,
                    payment_status=(
                        Sale.PAID
                        if balance_due == 0
                        else Sale.PARTIALLY_PAID
                        if amount_paid > 0
                        else Sale.UNPAID
                    ),
                )
                Sale.objects.filter(pk=sale.pk).update(
                    created_at=local_timestamp(
                        sale_date, (9, 13, 17)[sale_of_day]
                    )
                )
                for product, quantity, line_total in line_data:
                    product.quantity -= quantity
                    product.save(update_fields=["quantity", "updated_at"])
                    SaleItem.objects.create(
                        sale=sale,
                        product=product,
                        product_name=product.name,
                        product_sku=product.sku,
                        quantity=quantity,
                        unit_price=product.selling_price,
                        line_total=line_total,
                    )
                    movement = StockMovement.objects.create(
                        business=business,
                        product=product,
                        product_name=product.name,
                        product_sku=product.sku,
                        movement_type=StockMovement.SALE,
                        quantity_change=-quantity,
                        quantity_after=product.quantity,
                        note=f"Demo sale {sale.sale_number}",
                        recorded_by=user,
                    )
                    StockMovement.objects.filter(pk=movement.pk).update(
                        created_at=local_timestamp(
                            sale_date, (9, 13, 17)[sale_of_day]
                        )
                    )
                if balance_due and customer:
                    customer.outstanding_balance += balance_due
                    customer.save(
                        update_fields=["outstanding_balance", "updated_at"]
                    )
                sale_sequence += 1

    @staticmethod
    def create_expenses(business, user):
        today = timezone.localdate()
        for index, (title, category, amount, payment_method) in enumerate(EXPENSES):
            Expense.objects.create(
                business=business,
                title=title,
                description="Fictional weekly operating expense for demo data.",
                category=category,
                amount=Decimal(amount),
                payment_method=payment_method,
                date=today - timedelta(days=6 - index // 2),
                recorded_by=user,
            )

    @staticmethod
    def create_stock_alerts(business, user, products):
        for product, target_quantity in ((products[5], 2), (products[19], 0)):
            previous_quantity = product.quantity
            if previous_quantity == target_quantity:
                continue
            product.quantity = target_quantity
            product.save(update_fields=["quantity", "updated_at"])
            StockMovement.objects.create(
                business=business,
                product=product,
                product_name=product.name,
                product_sku=product.sku,
                movement_type=StockMovement.ADJUSTMENT,
                quantity_change=target_quantity - previous_quantity,
                quantity_after=target_quantity,
                note="Demo stock alert setup",
                recorded_by=user,
            )
