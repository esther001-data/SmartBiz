# SmartBiz API (current foundation)

Base URL: `http://127.0.0.1:8000/api`

Except for registration and login, endpoints require:

```http
Authorization: Bearer <access-token>
Content-Type: application/json
```

JWT access tokens expire after 30 minutes. Refresh tokens expire after one day.

## Authentication

| Method | Route | Purpose |
|---|---|---|
| POST | `/auth/register/` | Create an account |
| POST | `/auth/login/` | Obtain `access` and `refresh` tokens |
| POST | `/auth/token/refresh/` | Obtain a new access token (`{"refresh":"..."}`) |
| GET/PATCH | `/auth/me/` | Read or update the signed-in user's name/email |

Registration accepts `username`, `email`, `first_name`, `last_name`, and `password`. Login currently uses the Django username and password.

## Business profile

| Method | Route | Purpose |
|---|---|---|
| GET/POST | `/businesses/` | List the caller's businesses / create the first business |
| GET/PATCH/PUT | `/businesses/{id}/` | Read or update a caller-owned business |

Business fields include `name`, `description`, `industry`, `email`, `phone`, `address`, and `logo`. Each account can create one business in this MVP. The membership relation is already modeled for future multi-user/multi-business support.

## Inventory

| Method | Route | Purpose |
|---|---|---|
| GET/POST | `/products/` | List or create products |
| GET/PATCH/PUT/DELETE | `/products/{id}/` | Read, update, or delete an owned product |
| GET | `/stock-movements/` | Read stock-change history |

Product fields: `name`, `sku`, `description`, `category`, `buying_price`, `selling_price`, `quantity`, `minimum_stock`, and `image_url`. Responses also include computed `stock_status` (`in_stock`, `low_stock`, `out_of_stock`) and `inventory_value`.

Product list query parameters:

- `search`: searches product name, SKU, category, and description.
- `category`: exact case-insensitive category filter.
- `status`: `low_stock` or `out_of_stock`.
- `ordering`: `name`, `sku`, `quantity`, `buying_price`, or `selling_price` (prefix with `-` for descending).

Initial quantity is recorded as opening stock. Changing `quantity` through a product update records a signed manual-adjustment movement. Movement records include the product name/SKU snapshot, quantity change, resulting quantity, actor, and timestamp. Stock-movement history is read-only through this API.

## Customers

| Method | Route | Purpose |
|---|---|---|
| GET/POST | `/customers/` | List or register customers |
| GET/PATCH/PUT/DELETE | `/customers/{id}/` | Read, update, or delete an owned customer |

Customer fields: `full_name`, `phone`, `email`, and `address`. `outstanding_balance` is returned but read-only until sales and customer-credit workflows are implemented.

## Business isolation

Products, stock movements, and customers are filtered to businesses of the authenticated user. Business identifiers are never accepted from the client when creating these records. Requests for another business's object return not found rather than exposing the record.
