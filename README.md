# SmartBiz

SmartBiz is an eMobilis individual project: a business-management application for small and medium-sized businesses. The MVP uses React, Bootstrap 5, Recharts, Django REST Framework, JWT, and MySQL. It is designed to keep each business's records isolated from other businesses.

## Current implementation

Implemented in the current foundation phase:

- Account registration, login, JWT access/refresh, and editable profile.
- Business registration and profile editing.
- Tenant-scoped products and customers.
- Product search/category/status filtering and stock-level indicators.
- Auditable opening-stock and manual-adjustment movements.
- Sales with database transactions, row-locked stock, overselling protection, sale ledger entries, and customer-credit balance updates.
- Manual cash, M-Pesa, and credit payment recording; there is no Daraja integration.
- React UI for authentication, business setup, inventory, customers, sales/receipts, and a live inventory overview.

Expenses, suppliers, financial reporting, transaction-driven dashboard charts, demo data, and final UI polish are scheduled for the next implementation phase. PDF/Excel export and AI features are deferred.

## Architecture

- `frontend/`: React SPA, Bootstrap 5 styling, Recharts dependency, API client, and responsive workspace UI.
- `backend/config/`: Django settings, URLs, and application entry points.
- `backend/accounts/`: user registration and profile APIs.
- `backend/businesses/`: business profiles, membership/owner relationship, and tenant lookup.
- `backend/inventory/`: products and append-only stock-movement records.
- `backend/customers/`: customer profiles and outstanding balances maintained by credit sales.
- `backend/sales/`: sales, immutable item snapshots, manual payment records, and transactional stock/customer updates.
- Every business data query is filtered by the authenticated user's membership on the server. A business has a membership join table so the data model can support multiple users per business. The MVP currently limits a user to one business.

Financial and inventory amounts use decimal values. Inventory value is calculated from `buying_price × quantity`. Product stock changes made through the product API create a stock-movement record. Sales lock product and customer rows inside an atomic transaction before updating stock or customer credit, so concurrent requests cannot oversell and a failed sale leaves no partial changes.

## Requirements

- Windows, Python 3.13, Node.js/npm, and MySQL 8.0.
- A MySQL database named `smartbiz` and a MySQL user with access to it.
- The MySQL connection password is private: set it only in `backend\.env`. Never commit `.env` or send the password in chat.

## First-time setup (PowerShell)

From `C:\Users\Public\SmartBiz`:

```powershell
py -3.13 -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
Copy-Item backend\.env.example backend\.env
```

Edit `backend\.env` locally and set `DB_PASSWORD`. Replace `DJANGO_SECRET_KEY` with a generated secret (for example, run `py -3.13 -c "import secrets; print(secrets.token_urlsafe(64))"` and paste the output into the local file). Keep the file private and untracked.

Install frontend packages:

```powershell
Set-Location frontend
npm.cmd install
Copy-Item .env.example .env
Set-Location ..
```

The frontend environment file is optional when using the default local API URL. Change `VITE_API_BASE_URL` only when the backend runs at a different address.

## MySQL configuration

The backend defaults to the `django.db.backends.mysql` engine and reads `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT` from `backend\.env`. The example values target the provisioned local database at `127.0.0.1:3306`. After setting the password, apply migrations:

```powershell
Set-Location backend
.\.venv\Scripts\python.exe manage.py migrate
```

Do not switch the application database to SQLite. `SMARTBIZ_DB_ENGINE=sqlite` is an explicit test-only override for running the automated suite without using the local MySQL credentials.

## Run locally

Start the backend in one PowerShell window:

```powershell
Set-Location C:\Users\Public\SmartBiz\backend
.\.venv\Scripts\python.exe manage.py runserver
```

Start the frontend in another:

```powershell
Set-Location C:\Users\Public\SmartBiz\frontend
npm.cmd run dev
```

Open the Vite URL shown in the frontend terminal (normally `http://localhost:5173`). Create an account, create a business workspace, then add products and customers. The UI calls the Django API at `http://127.0.0.1:8000/api` by default.

## API documentation

See [documentation/API.md](documentation/API.md) for routes, authentication, filtering, and representative request shapes. All routes under `/api/` require a JWT except account registration and login.

## Tests and checks

The automated backend tests use isolated in-memory SQLite so they do not need the private MySQL password:

```powershell
Set-Location C:\Users\Public\SmartBiz\backend
$env:DJANGO_SECRET_KEY = "local-test-only"
$env:SMARTBIZ_DB_ENGINE = "sqlite"
.\.venv\Scripts\python.exe manage.py test accounts businesses inventory customers
```

Frontend checks:

```powershell
Set-Location C:\Users\Public\SmartBiz\frontend
npm.cmd run lint
npm.cmd run build
```

## Security and known limitations

- Passwords use Django's password hashing and password validators. API resources require JWT authentication.
- Business ownership is enforced through membership-filtered querysets and business assignment on the server; clients cannot choose the business foreign key.
- Configure a strong secret key, `DJANGO_DEBUG=False`, and a private `ADMIN_URL` before any non-local use. The admin path defaults to `admin/` only in debug mode; production startup requires `ADMIN_URL`. Restrict `DJANGO_ALLOWED_HOSTS` and `FRONTEND_ORIGIN` to the intended hosts.
- The current UI stores JWT tokens in browser local storage. Do not serve it over plain HTTP outside local development.
- Customer balances are read-only through customer endpoints and are maintained by credit sales.
- Product images currently accept URLs; upload handling is not part of this phase.
- M-Pesa is recorded manually; there is no live payment integration. Email/SMS and external deployment are not configured.

## Presentation workflow

After seeding a dedicated demo account, the local demo covers the dashboard, inventory, customer credit, sales, supplier stock purchases, expenses, and date-filtered reports. The command keeps demo records isolated from existing business data.

## Seed a demo workspace

Register a dedicated demo account in the app, then run this command from `backend` (replace `your_demo_username` with that account's username):

```powershell
.\.venv\Scripts\python.exe manage.py seed_demo_data --username your_demo_username
```

The command creates a Kijani Fresh Mart business if the account has none, then adds fictional Kenyan demo records (20 products, 12 customers, 4 suppliers, 21 sales, 14 expenses, and 4 purchases across the last week). It refuses to run when the selected business already contains operational records; it never deletes data or changes account credentials. Run it only for a dedicated demo account.
