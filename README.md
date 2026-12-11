# SmartBiz

SmartBiz is a business-management application built as an eMobilis individual project. It helps a small business keep track of products, stock, customers, sales, credit, supplier purchases and expenses, with a dashboard and date-filtered reports.

The project is a working MVP intended for a local demonstration. It is not deployed, and live M-Pesa/Daraja payments are not connected.

## Features

- Account registration, login and JWT authentication.
- Business profile creation and editing.
- Administrator accounts are directed to the admin panel and are blocked from creating business workspaces.
- Business-scoped products, customers, suppliers and expenses.
- Stock movement history for opening stock, manual adjustments, sales and purchases.
- Sales with database transactions, row locks and overselling prevention.
- Customer credit balances updated by successful credit sales.
- Supplier purchases that increase inventory and track amounts owed.
- Dashboard with sales, revenue, payments received, expenses, basic net profit, receivables and stock alerts.
- Date-filtered reports with daily, weekly and monthly sales summaries.
- Responsive React interface, loading/error feedback and empty states.
- Fictional Kenyan demo data generator for a dedicated empty demo business.

## Technology

| Area | Technology |
| --- | --- |
| Frontend | React, Bootstrap 5, Recharts |
| Backend | Python 3.13, Django 5.2, Django REST Framework |
| Authentication | JSON Web Tokens (Simple JWT) |
| Database | MySQL 8 |
| MySQL driver | PyMySQL |

The frontend communicates with Django through a REST API. Business ownership is enforced on the server, not just hidden in the interface.

## Project layout

```text
SmartBiz/
├── backend/          Django project, API applications and tests
├── frontend/         React application
├── documentation/    API reference
├── docs/             Project walkthrough PDF
└── README.md
```

Useful documentation:

- [API reference](documentation/API.md)
- [Code walkthrough PDF](docs/SmartBiz_Code_Walkthrough.pdf)

## Run locally (Windows PowerShell)

### Prerequisites

- Python 3.13
- Node.js and npm
- MySQL 8 with a database and user created
- Git

The project is configured for a local MySQL database named `smartbiz`. Create the database/user separately if they do not already exist. Never put a database password, Django secret key or other real credential in this README or in Git.

### 1. Configure the backend

From the repository root:

```powershell
py -3.13 -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
Copy-Item backend\.env.example backend\.env
```

Edit `backend\.env` locally. Set a private `DJANGO_SECRET_KEY` and the MySQL connection values, including `DB_PASSWORD`. Keep this file private and untracked. For local development, set `DJANGO_DEBUG=True`. The admin route uses `admin/` by default only when debug is enabled; set `ADMIN_URL` to a private path if you want to use another route. Production requires `ADMIN_URL`.

Apply database migrations:

```powershell
Set-Location backend
.\.venv\Scripts\python.exe manage.py migrate
```

Start the backend in this terminal:

```powershell
.\.venv\Scripts\python.exe manage.py runserver
```

### 2. Configure and run the frontend

Open another PowerShell terminal at the repository root:

```powershell
Set-Location frontend
npm.cmd install
Copy-Item .env.example .env
npm.cmd run dev
```

Open the Vite URL shown in the terminal (normally `http://localhost:5173`). The default API address is `http://127.0.0.1:8000/api`. If your backend is at another address, change `VITE_API_BASE_URL` in `frontend/.env`.

Register an account, create a business workspace, then add products and customers.

## Demo data

Use a dedicated demo account. Register it in the application first, then run from `backend`:

```powershell
.\.venv\Scripts\python.exe manage.py seed_demo_data --username your_demo_username
```

The command creates fictional records for a Kenyan grocery shop: 20 products, 12 customers, 4 suppliers, 21 sales, 14 expenses and 4 purchases across the past week. It refuses to seed a business that already has operational records; it does not overwrite existing data. The seed command has automated test coverage, but has not been run against the private working database.

## Tests and checks

Backend tests use the configured MySQL database by default. Django creates a temporary test database, so the MySQL account needs permission to create and drop test databases.

```powershell
Set-Location backend
$env:ADMIN_URL = "smartbiz-test-admin/"
.\.venv\Scripts\python.exe manage.py test
```

The custom `ADMIN_URL` also lets the admin-route test confirm that the old `/admin/` path is not mounted. Do not use a production admin path or production data for tests.

Run frontend lint and production build:

```powershell
Set-Location frontend
npm.cmd run lint
npm.cmd run build
```

Last verified on the project environment: 26 backend tests passed against MySQL 8.0.46; frontend lint passed; frontend build passed. The build currently reports that its main JavaScript chunk is larger than 500 kB (about 776 kB before gzip). Build output is in `frontend/dist/`.

## Important implementation notes

- Sale prices and totals are calculated by the backend from current product records.
- Sales and supplier purchases run in atomic database transactions. Product rows are locked while stock is checked and changed.
- A failed sale does not leave a partial sale, stock reduction or ledger entry.
- `cash`, `mpesa_manual` and `credit` are the available sales payment methods. M-Pesa is recorded manually; no Daraja request is sent.
- Dashboard and report revenue is total sales value. Payments received are displayed separately.
- “Basic net profit” is a simplified estimate: sales revenue minus recorded expenses. It is not full accounting profit and does not subtract cost of goods sold, taxes or other accounting adjustments.
- Customer and supplier balances are maintained by business transactions and are read-only through their profile APIs.
- The React app currently stores JWT tokens in browser local storage. Use HTTPS for any deployed environment.

## Known gaps

- No live deployment or hosting provider has been selected.
- Production hosting compatibility, including PyMySQL compatibility on a deployment host, has not been verified.
- No live Daraja/M-Pesa integration; it is a possible future phase.
- PDF/Excel report exports, email/SMS, product image uploads and AI features are not implemented.
- The current account flow supports one business per user, though the membership model supports a future multi-user relationship.
- The frontend build has a large-chunk warning noted above.

## Render + TiDB Cloud deployment preparation

Deployment is not performed by this repository setup. No Render or TiDB Cloud account or database has been created. The following instructions are for a later, user-approved deployment.

### Render service configuration

Create a **Python web service** from the repository root only after you approve hosting. Use:

| Render setting | Value |
| --- | --- |
| Runtime | Python |
| Python version | Read from root `.python-version` (3.13) |
| Build command | `bash build.sh` |
| Start command | `cd backend && python -m gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers ${WEB_CONCURRENCY:-1} --access-logfile -` |
| Health check path | `/` |
| Plan | Free, if you accept the limitations below |

Set these variables in the Render service's environment:

| Variable | Value to enter |
| --- | --- |
| `DJANGO_SECRET_KEY` | Generate a long random secret in Render; never reuse this example value. |
| `DJANGO_DEBUG` | `False` |
| `DJANGO_ALLOWED_HOSTS` | The Render hostname only, e.g. `your-service.onrender.com` (no scheme). |
| `CSRF_TRUSTED_ORIGINS` | `https://your-service.onrender.com` |
| `CORS_ALLOWED_ORIGINS` | `https://your-service.onrender.com`; same-origin hosting does not require CORS, but this variable is available if a separate frontend is added. |
| `ADMIN_URL` | A private, hard-to-guess path you choose, ending in `/`. Do not reuse the placeholder. |
| `DB_NAME` | Database name shown in TiDB's connection details. |
| `DB_USER` | TiDB username, including its generated instance prefix. |
| `DB_PASSWORD` | TiDB database password, entered only in Render's environment settings. |
| `DB_HOST` | TiDB host shown in its connection details, without protocol. |
| `DB_PORT` | TiDB connection port (typically `4000`; use the value TiDB provides). |
| `DB_SSL` | `True` |
| `DB_SSL_CA` | Optional path to a trusted CA bundle. Leave empty to use the Render runtime's system CA roots, or set a mounted CA bundle path if required. |

Do **not** set `VITE_API_BASE_URL` for this combined deployment: production React defaults to same-origin `/api`. In local development, the default remains `http://127.0.0.1:8000/api`.

The build script installs the backend dependencies, downloads and checksum-verifies Node.js 26.15.0 if it is not already cached, runs `npm ci` and the Vite production build, then runs Django `collectstatic` and `migrate`. The application starts with Gunicorn. WhiteNoise serves collected static assets, while Django serves the React `index.html` for client-side page routes. `/api/`, `/static/`, and admin URLs are excluded from the React fallback.

### TiDB Cloud Starter checklist (when you create it)

- [ ] Choose **MySQL-compatible TiDB Cloud Starter**, not the PostgreSQL-compatible option.
- [ ] Enable the public endpoint if using a Render Free web service; use the connection settings shown by TiDB.
- [ ] Configure TiDB's IP access rules using the [regional outbound IP ranges](https://render.com/docs/outbound-ip-addresses) shown for the Render service in its dashboard. These ranges are shared by services in that region and the service might use any listed address; Render offers dedicated outbound IPs as a separate option if you later require exclusive static IPs.
- [ ] Copy the database name, host, port, generated username (including its prefix), and password directly into the environment variables above. Never send credentials in chat.
- [ ] Keep TLS enabled. TiDB Cloud Starter requires TLS for public connections; SmartBiz uses PyMySQL with certificate-chain and hostname verification.
- [ ] TiDB Cloud Starter's current MySQL-compatible free allowance is documented as 5 GiB row storage, 5 GiB columnar storage and 50 million request units per eligible instance per month, for up to five eligible instances in an organization. Usage beyond the allowance may require a spending limit and can be subject to throttling or connection restrictions; check the current TiDB pricing before creating anything.

### Render Free limitations to consider

Render's current free web-service documentation lists 512 MB RAM and 0.1 CPU, spin-down after 15 minutes without inbound traffic (the next request can wait about a minute for spin-up), ephemeral local storage, and 750 free instance hours per workspace per month. The Hobby workspace includes 500 build-pipeline minutes per month. Render also notes that unusually high service-initiated internet traffic, including external database access, can result in suspension. This is suitable for a demonstration, not a production availability promise. Check [Render Free services](https://render.com/docs/free) and [current pricing](https://render.com/pricing) before approval.

### SSL sales-concurrency check against TiDB

The optional script `backend/scripts/check_tidb_sales_ssl.py` first verifies the active PyMySQL connection is TLS-encrypted with certificate verification and hostname checking. It then creates a uniquely named temporary business/product, verifies an oversell is rejected without writes, races two concurrent sales against limited stock, checks that only one sale succeeds and the ledger/quantity agree, and deletes only its own temporary business and user.

After you create/configure TiDB and place its connection details only in `backend\.env`:

1. Set `DJANGO_DEBUG=False`, a non-empty `DJANGO_ALLOWED_HOSTS`, `ADMIN_URL`, `DB_SSL=True`, and the TiDB `DB_*` values. If the system trust store is not sufficient, set `DB_SSL_CA` to the local path of the TiDB-trusted CA bundle.
2. From PowerShell, run migrations against that TiDB database:

   ```powershell
   Set-Location C:\Users\Public\SmartBiz\backend
   .\.venv\Scripts\python.exe manage.py migrate
   ```

3. Explicitly enable the data-writing integration check for this command only, then run it:

   ```powershell
   $env:RUN_TIDB_SALES_CHECK = "yes"
   .\.venv\Scripts\python.exe scripts\check_tidb_sales_ssl.py
   Remove-Item Env:\RUN_TIDB_SALES_CHECK
   ```

4. Expect a `PASS` line confirming verified TLS, rejected oversell, one successful/one rejected simultaneous sale, and consistent stock/ledger. The script does not use Django's test database; it creates and removes only its own uniquely identified temporary records in the configured database.

This remote TiDB-specific script has **not** been run because no TiDB cluster or connection details have been provided. Local MySQL tests do not prove compatibility with TiDB Cloud.

### Official platform references

- [Render Django deployment guide](https://render.com/docs/deploy-django)
- [Render web services and port binding](https://render.com/docs/web-services)
- [Render Python version configuration](https://render.com/docs/python-version)
- [TiDB Starter connection instructions](https://docs.pingcap.com/tidbcloud/connect-to-tidb-cluster-serverless/)
- [TiDB Starter TLS requirements](https://docs.pingcap.com/tidbcloud/secure-connections-to-serverless-clusters/)
- [TiDB Starter plan and free quota](https://docs.pingcap.com/tidbcloud/select-cluster-tier/)

## License

No license has been specified yet. Do not assume this project is available for reuse or redistribution without the author's permission.
