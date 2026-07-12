# 📚 API Reference Guide

Complete documentation of all API endpoints for Smart Digital Ledger.

## 🌐 Base URL

```
http://127.0.0.1:8000
```

## 📖 Interactive API Documentation

- **Swagger UI**: http://127.0.0.1:8000/docs ← **Recommended!**
- **ReDoc**: http://127.0.0.1:8000/redoc

## ✅ Health Check

### Check if API is running

**Endpoint:**
```
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "message": "API is running"
}
```

**Example:**
```bash
curl http://127.0.0.1:8000/health
```

---

## 👥 CUSTOMERS API

### 1. Create Customer

**Endpoint:**
```
POST /customers
```

**Request Body:**
```json
{
  "name": "Raj Poultry Store",
  "phone": "9876543210"
}
```

**Response (201 Created):**
```json
{
  "id": 1,
  "name": "Raj Poultry Store",
  "phone": "9876543210",
  "created_at": "2024-01-15T10:30:00"
}
```

**Example:**
```bash
curl -X POST http://127.0.0.1:8000/customers \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Raj Poultry Store",
    "phone": "9876543210"
  }'
```

---

### 2. Get All Customers

**Endpoint:**
```
GET /customers?skip=0&limit=100
```

**Query Parameters:**
- `skip` (integer, default: 0) - Number of records to skip
- `limit` (integer, default: 100, max: 1000) - Number of records to return

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "name": "Raj Poultry Store",
    "phone": "9876543210",
    "created_at": "2024-01-15T10:30:00"
  },
  {
    "id": 2,
    "name": "Kumar Shop",
    "phone": "9123456789",
    "created_at": "2024-01-15T11:00:00"
  }
]
```

**Example:**
```bash
curl http://127.0.0.1:8000/customers?limit=50
```

---

### 3. Get Customer by ID

**Endpoint:**
```
GET /customers/{customer_id}
```

**Path Parameters:**
- `customer_id` (integer, required) - Customer ID

**Response (200 OK):**
```json
{
  "id": 1,
  "name": "Raj Poultry Store",
  "phone": "9876543210",
  "created_at": "2024-01-15T10:30:00"
}
```

**Example:**
```bash
curl http://127.0.0.1:8000/customers/1
```

---

### 4. Update Customer

**Endpoint:**
```
PUT /customers/{customer_id}
```

**Request Body (all fields optional):**
```json
{
  "name": "Updated Store Name",
  "phone": "9999999999"
}
```

**Response (200 OK):**
```json
{
  "id": 1,
  "name": "Updated Store Name",
  "phone": "9999999999",
  "created_at": "2024-01-15T10:30:00"
}
```

**Example:**
```bash
curl -X PUT http://127.0.0.1:8000/customers/1 \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Updated Store Name"
  }'
```

---

### 5. Delete Customer

**Endpoint:**
```
DELETE /customers/{customer_id}
```

**Response (200 OK):**
```json
{
  "message": "Customer 'Raj Poultry Store' deleted successfully",
  "customer_id": 1
}
```

**Example:**
```bash
curl -X DELETE http://127.0.0.1:8000/customers/1
```

---

### 6. Get Customer History

**Endpoint:**
```
GET /customers/{customer_id}/history
```

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "bill_no": "BILL001",
    "weight": 35.40,
    "rate": 135.00,
    "total_amount": 4779.00,
    "sale_date": "2024-01-15"
  }
]
```

**Example:**
```bash
curl http://127.0.0.1:8000/customers/1/history
```

---

## 💰 SALES API

### 1. Create Sale

**Endpoint:**
```
POST /sales
```

**Request Body:**
```json
{
  "bill_no": "BILL001",
  "customer_id": 1,
  "weight": 35.40,
  "rate": 135,
  "sale_date": "2024-01-15"
}
```

**Important:** Total amount is **automatically calculated**:
- total_amount = weight × rate
- Example: 35.40 × 135 = 4,779

**Response (201 Created):**
```json
{
  "id": 1,
  "bill_no": "BILL001",
  "customer_id": 1,
  "weight": 35.40,
  "rate": 135.00,
  "total_amount": 4779.00,
  "sale_date": "2024-01-15",
  "created_at": "2024-01-15T10:35:00",
  "customer": {
    "id": 1,
    "name": "Raj Poultry Store",
    "phone": "9876543210",
    "created_at": "2024-01-15T10:30:00"
  }
}
```

**Example:**
```bash
curl -X POST http://127.0.0.1:8000/sales \
  -H "Content-Type: application/json" \
  -d '{
    "bill_no": "BILL001",
    "customer_id": 1,
    "weight": 35.40,
    "rate": 135
  }'
```

---

### 2. Get All Sales

**Endpoint:**
```
GET /sales?skip=0&limit=100&customer_id=1&start_date=2024-01-01&end_date=2024-01-31
```

**Query Parameters:**
- `skip` (integer, default: 0)
- `limit` (integer, default: 100, max: 1000)
- `customer_id` (integer, optional) - Filter by customer
- `start_date` (date, optional) - Format: YYYY-MM-DD
- `end_date` (date, optional) - Format: YYYY-MM-DD

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "bill_no": "BILL001",
    "customer_id": 1,
    "weight": 35.40,
    "rate": 135.00,
    "total_amount": 4779.00,
    "sale_date": "2024-01-15",
    "created_at": "2024-01-15T10:35:00",
    "customer": {...}
  }
]
```

**Example - Get sales for specific customer:**
```bash
curl "http://127.0.0.1:8000/sales?customer_id=1&limit=50"
```

**Example - Get sales in date range:**
```bash
curl "http://127.0.0.1:8000/sales?start_date=2024-01-01&end_date=2024-01-31"
```

---

### 3. Get Today's Sales

**Endpoint:**
```
GET /sales/today/
```

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "bill_no": "BILL001",
    "customer_id": 1,
    "weight": 35.40,
    "rate": 135.00,
    "total_amount": 4779.00,
    "sale_date": "2024-01-15"
  }
]
```

**Example:**
```bash
curl http://127.0.0.1:8000/sales/today/
```

---

### 4. Get Sale by ID

**Endpoint:**
```
GET /sales/{sale_id}
```

**Response (200 OK):**
```json
{
  "id": 1,
  "bill_no": "BILL001",
  "customer_id": 1,
  "weight": 35.40,
  "rate": 135.00,
  "total_amount": 4779.00,
  "sale_date": "2024-01-15",
  "created_at": "2024-01-15T10:35:00",
  "customer": {...}
}
```

**Example:**
```bash
curl http://127.0.0.1:8000/sales/1
```

---

### 5. Update Sale

**Endpoint:**
```
PUT /sales/{sale_id}
```

**Request Body (all fields optional):**
```json
{
  "bill_no": "BILL001_UPDATED",
  "weight": 40.00,
  "rate": 140
}
```

**Note:** If weight or rate is updated, total_amount is **automatically recalculated**.

**Response (200 OK):**
```json
{
  "id": 1,
  "bill_no": "BILL001_UPDATED",
  "weight": 40.00,
  "rate": 140.00,
  "total_amount": 5600.00,
  "customer": {...}
}
```

**Example:**
```bash
curl -X PUT http://127.0.0.1:8000/sales/1 \
  -H "Content-Type: application/json" \
  -d '{
    "weight": 40.00,
    "rate": 140
  }'
```

---

### 6. Delete Sale

**Endpoint:**
```
DELETE /sales/{sale_id}
```

**Response (200 OK):**
```json
{
  "message": "Sale 'BILL001' deleted successfully",
  "sale_id": 1
}
```

**Example:**
```bash
curl -X DELETE http://127.0.0.1:8000/sales/1
```

---

## 📊 DASHBOARD API

### 1. Get Dashboard Metrics

**Endpoint:**
```
GET /dashboard
```

**Response (200 OK):**
```json
{
  "today_revenue": 9029.00,
  "total_revenue": 45000.00,
  "total_weight_sold": 320.50,
  "total_customers": 5,
  "today_transactions": 2,
  "total_transactions": 12
}
```

**Example:**
```bash
curl http://127.0.0.1:8000/dashboard
```

---

### 2. Get Recent Transactions

**Endpoint:**
```
GET /dashboard/recent-transactions?limit=10
```

**Query Parameters:**
- `limit` (integer, default: 10, max: 100) - Number of recent transactions

**Response (200 OK):**
```json
[
  {
    "id": 2,
    "bill_no": "BILL002",
    "customer_name": "Kumar Shop",
    "weight": 34.00,
    "rate": 125.00,
    "total_amount": 4250.00,
    "sale_date": "2024-01-15"
  },
  {
    "id": 1,
    "bill_no": "BILL001",
    "customer_name": "Raj Poultry Store",
    "weight": 35.40,
    "rate": 135.00,
    "total_amount": 4779.00,
    "sale_date": "2024-01-15"
  }
]
```

**Example:**
```bash
curl "http://127.0.0.1:8000/dashboard/recent-transactions?limit=5"
```

---

### 3. Get Daily Revenue

**Endpoint:**
```
GET /dashboard/daily-revenue/{day_date}
```

**Path Parameters:**
- `day_date` (date) - Format: YYYY-MM-DD

**Response (200 OK):**
```json
{
  "date": "2024-01-15",
  "total_revenue": 9029.00,
  "total_weight": 69.40,
  "transaction_count": 2,
  "average_transaction": 4514.50,
  "transactions": [
    {
      "bill_no": "BILL001",
      "customer": "Raj Poultry Store",
      "weight": 35.40,
      "rate": 135.00,
      "total_amount": 4779.00
    },
    {
      "bill_no": "BILL002",
      "customer": "Kumar Shop",
      "weight": 34.00,
      "rate": 125.00,
      "total_amount": 4250.00
    }
  ]
}
```

**Example:**
```bash
curl "http://127.0.0.1:8000/dashboard/daily-revenue/2024-01-15"
```

---

### 4. Get Monthly Revenue

**Endpoint:**
```
GET /dashboard/monthly-revenue/{year}/{month}
```

**Path Parameters:**
- `year` (integer) - Format: YYYY
- `month` (integer) - 1-12

**Response (200 OK):**
```json
{
  "year": 2024,
  "month": 1,
  "total_revenue": 45000.00,
  "total_weight": 320.50,
  "transaction_count": 12,
  "average_daily_revenue": 1500.00,
  "daily_breakdown": {
    "2024-01-01": {
      "revenue": 5000.00,
      "weight": 40.00,
      "transactions": 1
    },
    "2024-01-02": {
      "revenue": 7500.00,
      "weight": 60.00,
      "transactions": 2
    }
  }
}
```

**Example:**
```bash
curl "http://127.0.0.1:8000/dashboard/monthly-revenue/2024/1"
```

---

### 5. Get Top Customers

**Endpoint:**
```
GET /dashboard/top-customers?limit=10&days=30
```

**Query Parameters:**
- `limit` (integer, default: 10, max: 50) - Number of top customers
- `days` (integer, default: 30, max: 365) - Time period in days

**Response (200 OK):**
```json
[
  {
    "customer_id": 1,
    "customer_name": "Raj Poultry Store",
    "total_revenue": 9500.00,
    "total_weight": 75.00,
    "transaction_count": 3,
    "average_transaction": 3166.67
  },
  {
    "customer_id": 2,
    "customer_name": "Kumar Shop",
    "total_revenue": 8500.00,
    "total_weight": 65.00,
    "transaction_count": 2,
    "average_transaction": 4250.00
  }
]
```

**Example:**
```bash
curl "http://127.0.0.1:8000/dashboard/top-customers?limit=5&days=30"
```

---

### 6. Get Weekly Summary

**Endpoint:**
```
GET /dashboard/weekly-summary
```

**Response (200 OK):**
```json
{
  "week_start": "2024-01-08",
  "week_end": "2024-01-14",
  "total_revenue": 25000.00,
  "total_weight": 200.00,
  "transaction_count": 8,
  "daily_breakdown": {
    "Monday": {
      "date": "2024-01-08",
      "revenue": 3000.00,
      "weight": 30.00,
      "transactions": 1
    },
    "Tuesday": {
      "date": "2024-01-09",
      "revenue": 4000.00,
      "weight": 40.00,
      "transactions": 2
    }
  }
}
```

**Example:**
```bash
curl "http://127.0.0.1:8000/dashboard/weekly-summary"
```

---

## 🔄 HTTP Status Codes

| Code | Meaning | Example |
|------|---------|---------|
| 200 | OK | Successful GET request |
| 201 | Created | Successful POST request |
| 400 | Bad Request | Invalid input data |
| 404 | Not Found | Resource doesn't exist |
| 500 | Server Error | Internal server error |

---

## 🚀 Common Use Cases

### Use Case 1: Add Customer and Create Sale

```bash
# 1. Create customer
curl -X POST http://127.0.0.1:8000/customers \
  -H "Content-Type: application/json" \
  -d '{"name": "New Store", "phone": "9876543210"}'

# Response: {"id": 1, "name": "New Store", ...}

# 2. Create sale for that customer (ID: 1)
curl -X POST http://127.0.0.1:8000/sales \
  -H "Content-Type: application/json" \
  -d '{
    "bill_no": "BILL001",
    "customer_id": 1,
    "weight": 50,
    "rate": 100
  }'

# Response: {"total_amount": 5000, ...}
```

### Use Case 2: Get Sales for Date Range

```bash
# Get all sales between Jan 1 and Jan 31, 2024
curl "http://127.0.0.1:8000/sales?start_date=2024-01-01&end_date=2024-01-31"
```

### Use Case 3: Export Daily Report

```bash
# Get today's detailed revenue report
curl http://127.0.0.1:8000/dashboard/daily-revenue/2024-01-15 \
  | jq . > daily_report.json
```

---

## 💡 Tips

✅ Use Swagger UI (`/docs`) for interactive testing  
✅ All dates are in YYYY-MM-DD format  
✅ All monetary amounts are in INR (₹)  
✅ All times are in UTC  
✅ Total amount is always automatically calculated  

---

## 🔗 Related Documentation

- [README.md](README.md) - Full project documentation
- [SETUP_GUIDE.md](SETUP_GUIDE.md) - Installation and setup
- Swagger UI: http://127.0.0.1:8000/docs

