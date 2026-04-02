# Wallos API Endpoints

Base URL: Your Wallos instance URL (set via `WALLOS_URL` environment variable)

All GET endpoints accept `api_key` as a query parameter.
All POST/mutation endpoints require session authentication (PHPSESSID cookie from `/login.php`).

## Read Endpoints (API Key Auth)

### GET /api/subscriptions/get_subscriptions.php

Returns all subscriptions.

**Query Parameters:**
- `api_key` (required)
- `member` — comma-separated member IDs
- `category` — comma-separated category IDs
- `payment` — comma-separated payment method IDs
- `state` — `0` (active) or `1` (inactive)
- `sort` — `name`, `id`, `next_payment`, `price`, `payer_user_id`, `category_id`, `payment_method_id`, `inactive`, `alphanumeric`
- `disabled_to_bottom` — `true`/`false`
- `convert_currency` — `true`/`false`

**Response:**
```json
{
  "success": true,
  "title": "subscriptions",
  "subscriptions": [
    {
      "id": 1,
      "name": "Netflix",
      "price": "15.99",
      "currency_id": 1,
      "category_id": 2,
      "category_name": "Entertainment",
      "payment_method_id": 1,
      "payment_method_name": "Credit Card",
      "payer_user_id": 1,
      "payer_user_name": "User",
      "cycle": 3,
      "frequency": 1,
      "next_payment": "2026-05-01",
      "start_date": "2024-01-01",
      "auto_renew": 1,
      "inactive": 0,
      "notify": 1,
      "notify_days_before": 3,
      "notes": "",
      "url": "https://netflix.com"
    }
  ]
}
```

### GET /api/categories/get_categories.php

**Response:**
```json
{
  "success": true,
  "title": "categories",
  "categories": [
    {"id": 1, "name": "No category", "order": 1, "in_use": false}
  ]
}
```

### GET /api/currencies/get_currencies.php

**Response:**
```json
{
  "success": true,
  "title": "currencies",
  "main_currency": 1,
  "currencies": [
    {"id": 1, "name": "US Dollar", "symbol": "$", "code": "USD"}
  ]
}
```

### GET /api/payment_methods/get_payment_methods.php

**Response:**
```json
{
  "success": true,
  "title": "payment_methods",
  "payment_methods": [
    {"id": 1, "name": "Credit Card", "icon": "..."}
  ]
}
```

### GET /api/household/get_household.php

**Response:**
```json
{
  "success": true,
  "title": "household",
  "household": [
    {"id": 1, "name": "User", "email": "user@example.com"}
  ]
}
```

## Write Endpoints (Session Auth Required)

### POST /endpoints/subscription/add.php

**Content-Type:** `application/x-www-form-urlencoded`

**Fields:** `name`, `price`, `currency_id`, `cycle`, `frequency`, `category_id`, `payment_method_id`, `payer_user_id`, `start_date`, `next_payment`, `auto_renew` (0/1), `notes`, `url`, `notifications` (0/1), `notify_days_before`

### POST /endpoints/subscription/edit.php

Same fields as add, plus `id` (required).

### GET /endpoints/categories/category.php

**Query Parameters:** `action` (add/edit/delete), `name`, `categoryId`

### POST /endpoints/payments/add.php

**Content-Type:** `multipart/form-data`

**Fields:** `paymentname`, `icon-url`

### GET /endpoints/currency/currency.php

**Query Parameters:** `action` (add), `code`, `name`, `symbol`

### GET /endpoints/household/household.php

**Query Parameters:** `action` (add), `name`, `email`

## Cycle Values

| Value | Period |
|-------|--------|
| 1 | Daily |
| 2 | Weekly |
| 3 | Monthly |
| 4 | Yearly |

Frequency is a multiplier: cycle=3 + frequency=3 = every 3 months (quarterly).
