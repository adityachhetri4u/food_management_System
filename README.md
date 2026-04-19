# Food Management System (Flask + React + MySQL)

A clean full-stack Food Management System with:
- Flask REST API backend (MVC-style layering)
- MySQL connection pool and transaction-safe order/payment flows
- React frontend (login, menu, cart, order summary)
- JWT authentication with access + refresh token flow

## 1. Project Structure

```text
food_Management_System/
  backend/
    app/
      config.py
      db/pool.py
      middleware/auth.py
      controllers/
      services/
      routes/
      utils/
    requirements.txt
    run.py
    .env.example
  frontend/
    src/
      api/client.js
      context/
      pages/
      components/
      App.jsx
      main.jsx
      styles.css
    package.json
    .env.example
  README.md
```

## 2. Backend Architecture (Brief Flow)

### Request Flow
1. Route receives request.
2. Controller reads request data.
3. Service executes business logic and SQL.
4. DB pool returns MySQL connection/cursor.
5. Controller returns JSON response.

### Layer Roles
- `routes/`: Endpoint definitions
- `controllers/`: HTTP request/response handling
- `services/`: Business logic + SQL queries
- `db/pool.py`: MySQL connection pool + transaction helper
- `middleware/auth.py`: JWT validation + role protection
- `utils/security.py`: bcrypt hashing + JWT generation

## 3. DBMS Concepts Implemented

### Normalization
- Related data is fetched using joins (`ORDERS` + `RESTAURANT`, `ORDER_DETAILS` + `FOOD_ITEM`, etc.).
- No duplicated denormalized values are stored in backend code.

### Transactions
- `POST /api/orders` uses transaction: insert `ORDERS` + insert `ORDER_DETAILS` + commit/rollback.
- `POST /api/payments` uses transaction: lock order + insert `PAYMENT` + update order status + commit/rollback.

### Concurrency Control
- `SELECT ... FOR UPDATE` used while placing orders to lock selected food rows.
- Availability validated before order insert.
- Payment processing locks target order row to avoid race conditions.

## 4. API Endpoints

### Auth
- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/auth/refresh`

### Restaurants & Food
- `GET /api/restaurants`
- `GET /api/foods?restaurant_id=&category=&is_veg=`

### Orders
- `POST /api/orders` (JWT required)
- `GET /api/orders/:user_id` (JWT required)

### Payments
- `POST /api/payments` (JWT required)

### Delivery
- `POST /api/delivery/assign` (ADMIN)
- `PATCH /api/delivery/:order_id/status` (ADMIN)

### Admin Dashboard
- `GET /api/admin/stats` (ADMIN)
- `GET /api/admin/orders` (ADMIN)
- `GET /api/admin/users` (ADMIN)
- `GET /api/admin/restaurants` (ADMIN)

## 5. Setup Instructions

## Backend Setup (Windows PowerShell)

1. Go to backend folder:
```powershell
cd backend
```

2. Create and activate virtual environment:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Install dependencies:
```powershell
pip install -r requirements.txt
```

4. Create `.env` from `.env.example` and set your MySQL credentials.

5. Start backend:
```powershell
python run.py
```

Backend runs on `http://localhost:5000` by default.

## Frontend Setup

1. Open new terminal and go to frontend folder:
```powershell
cd frontend
```

2. Install dependencies:
```powershell
npm install
```

3. Create `.env` from `.env.example`.

4. Start frontend:
```powershell
npm run dev
```

Frontend runs on `http://localhost:5173` by default.

## 6. Sample Request Payloads

### Register
```json
{
  "full_name": "Aarav Singh",
  "email": "aarav@example.com",
  "password": "StrongPass@123",
  "role": "USER"
}
```

### Login
```json
{
  "email": "aarav@example.com",
  "password": "StrongPass@123"
}
```

### Place Order
```json
{
  "restaurant_id": 1,
  "items": [
    { "food_item_id": 3, "quantity": 2 },
    { "food_item_id": 6, "quantity": 1 }
  ]
}
```

### Process Payment
```json
{
  "order_id": 101,
  "amount": 650,
  "payment_method": "CARD"
}
```

## 7. Important Notes About Existing MySQL Schema

Because your DB is pre-created, ensure these columns exist or adjust SQL names in services accordingly:
- `USER`: `user_id`, `full_name`, `email`, `password_hash`, `role`, `created_at`
- `RESTAURANT`: `restaurant_id`, `name`, `cuisine_type`, `is_active`
- `FOOD_ITEM`: `food_item_id`, `restaurant_id`, `item_name`, `description`, `category`, `price`, `is_veg`, `is_available`
- `ORDERS`: `order_id`, `user_id`, `restaurant_id`, `order_status`, `total_amount`, `created_at`
- `ORDER_DETAILS`: `order_id`, `food_item_id`, `quantity`, `unit_price`, `subtotal`
- `PAYMENT`: `payment_id`, `order_id`, `user_id`, `amount`, `payment_method`, `payment_status`, `paid_at`
- `DELIVERY`: `delivery_id`, `order_id`, `delivery_person_id`, `delivery_status`, `assigned_at`, `delivered_at`

If your schema uses different column names, update SQL in `backend/app/services/*.py`.

## 8. Beginner-Friendly Learning Map

- Start from `backend/app/routes/` to see endpoint mapping.
- Then open `backend/app/controllers/` to see input/output handling.
- Finally read `backend/app/services/` to understand SQL, transactions, and locks.
- In frontend, start with `src/App.jsx`, then pages in `src/pages/`.

This gives you a clear view of full-stack request flow from UI to database.
