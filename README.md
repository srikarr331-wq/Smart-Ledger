# 📚 Smart Digital Ledger

A complete production-ready application for managing wholesale poultry business transactions.

## 🎯 Features

### 1. **Sales Entry**
- ✅ Automatic total amount calculation (Weight × Rate)
- ✅ Bill number tracking
- ✅ Customer selection
- ✅ Date-based transaction recording
- ✅ Real-time revenue calculation

### 2. **Customer Management**
- ✅ Add new customers
- ✅ Edit customer information
- ✅ View customer history
- ✅ Phone number management

### 3. **Dashboard Analytics**
- ✅ Today's revenue
- ✅ Total revenue (all-time)
- ✅ Total weight sold
- ✅ Customer count
- ✅ Recent transactions
- ✅ Top customers (last 30 days)

### 4. **Sales History & Reporting**
- ✅ View all transactions
- ✅ Filter by customer
- ✅ Filter by date range
- ✅ Search functionality
- ✅ Export to Excel

### 5. **Reports**
- ✅ Daily reports
- ✅ Monthly reports
- ✅ Top customer analysis
- ✅ Revenue trends

## 🛠️ Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: Streamlit
- **Database**: SQLite
- **ORM**: SQLAlchemy
- **Validation**: Pydantic
- **Data Processing**: Pandas

## 📁 Project Structure

```
smart-ledger/
├── api/
│   ├── __init__.py              # Package initialization
│   ├── main.py                  # FastAPI application
│   ├── database.py              # Database configuration
│   ├── models.py                # SQLAlchemy models
│   ├── schemas.py               # Pydantic schemas
│   ├── sales.py                 # Sales endpoints
│   ├── customers.py             # Customer endpoints
│   └── dashboard.py             # Dashboard endpoints
├── data/
│   └── ledger.db               # SQLite database (auto-created)
├── app.py                       # Streamlit frontend
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## 🚀 Quick Start

### Step 1: Install Dependencies

```bash
# Navigate to the project directory
cd smart-ledger

# Create a virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install required packages
pip install -r requirements.txt
```

### Step 2: Start the Backend (FastAPI)

Open a terminal and run:

```bash
python -m uvicorn api.main:app --reload
```

The API will be available at:
- **API Documentation**: http://127.0.0.1:8000/docs
- **Alternative API Docs**: http://127.0.0.1:8000/redoc
- **Health Check**: http://127.0.0.1:8000/health

### Step 3: Start the Frontend (Streamlit)

Open another terminal and run:

```bash
streamlit run app.py
```

The frontend will open at: http://localhost:8501

## 📖 Usage Guide

### 💰 Sales Entry

1. Navigate to **💰 Sales Entry** tab
2. Fill in the following details:
   - **Bill Number**: Unique identifier (e.g., BILL001)
   - **Customer Name**: Select from existing customers
   - **Weight (kg)**: Weight of chicken in kilograms
   - **Rate (₹/kg)**: Rate per kilogram
3. **Total Amount** is automatically calculated
4. Click **💾 Save Sale**

**Example:**
- Weight: 35.40 kg
- Rate: ₹135 per kg
- **Auto-calculated Total: ₹4,779.00** (35.40 × 135)

### 👥 Customer Management

1. Navigate to **👥 Customer Management**
2. **Add Customer Tab**:
   - Enter customer name
   - Enter phone number (optional)
   - Click **➕ Add Customer**
3. **View Customers Tab**: See all registered customers

### 🏠 Dashboard

- **View real-time metrics**:
  - Today's revenue
  - Total revenue
  - Total weight sold
  - Number of customers
- **See recent transactions**
- **View top customers**

### 📊 Sales History

1. Navigate to **📊 Sales History**
2. Use filters:
   - Filter by customer
   - Filter by date range
3. View detailed transaction list
4. **📥 Download Excel**: Export data to Excel file

### 📈 Reports

1. **Daily Report**: View transactions for a specific date
2. **Monthly Report**: Analyze monthly performance
3. **Top Customers**: Identify best customers

## 🔗 API Endpoints

### Customers

```
POST   /customers                  # Create customer
GET    /customers                  # List all customers
GET    /customers/{id}             # Get customer details
PUT    /customers/{id}             # Update customer
DELETE /customers/{id}             # Delete customer
GET    /customers/{id}/history     # Get customer sales history
```

### Sales

```
POST   /sales                      # Create sale
GET    /sales                      # List sales (with filters)
GET    /sales/{id}                 # Get sale details
PUT    /sales/{id}                 # Update sale
DELETE /sales/{id}                 # Delete sale
GET    /sales/today/               # Get today's sales
```

### Dashboard

```
GET    /dashboard                       # Get dashboard metrics
GET    /dashboard/recent-transactions   # Get recent sales
GET    /dashboard/daily-revenue/{date}  # Get daily revenue
GET    /dashboard/monthly-revenue/{year}/{month}  # Get monthly revenue
GET    /dashboard/top-customers         # Get top customers
GET    /dashboard/weekly-summary        # Get weekly summary
```

## 💾 Database Schema

### Customers Table
```sql
CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(15) UNIQUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Sales Table
```sql
CREATE TABLE sales (
    id INTEGER PRIMARY KEY,
    bill_no VARCHAR(50) UNIQUE NOT NULL,
    customer_id INTEGER NOT NULL FOREIGN KEY,
    weight FLOAT NOT NULL,
    rate FLOAT NOT NULL,
    total_amount FLOAT NOT NULL,
    sale_date DATE NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

## ⚙️ Configuration

### Environment Setup

Create a `.env` file (optional) for configuration:

```
API_HOST=127.0.0.1
API_PORT=8000
DATABASE_URL=sqlite:///data/ledger.db
```

### Database Location

The SQLite database is automatically created at:
```
smart-ledger/data/ledger.db
```

## 🐛 Troubleshooting

### API Connection Error
**Problem**: Streamlit shows "API Connection Failed"
**Solution**: 
1. Ensure FastAPI backend is running
2. Check if running on correct port (8000)
3. Run: `python -m uvicorn api.main:app --reload`

### Port Already in Use
**Problem**: Port 8000 or 8501 is already in use
**Solution**:
```bash
# For API (different port):
python -m uvicorn api.main:app --reload --port 8001

# For Streamlit (different port):
streamlit run app.py --server.port 8502
```

### Database Error
**Problem**: Database file is corrupted or missing
**Solution**:
1. Delete `data/ledger.db`
2. Restart the API - database will be recreated automatically
3. Re-add customers and transactions

### Import Errors
**Problem**: Module not found errors
**Solution**:
```bash
# Reinstall all dependencies
pip install -r requirements.txt --force-reinstall
```

## 📊 Example Workflow

1. **Start Fresh**:
   - Open Dashboard - should show 0 customers, 0 revenue
   
2. **Add Customers**:
   - Go to Customer Management
   - Add: "Raj Store", phone: 9876543210
   - Add: "Kumar Shop", phone: 9123456789

3. **Create Sales**:
   - Go to Sales Entry
   - Create Sale 1: Bill001, Raj Store, 35.40 kg, ₹135/kg = ₹4,779
   - Create Sale 2: Bill002, Kumar Shop, 34.00 kg, ₹125/kg = ₹4,250

4. **View Dashboard**:
   - Today's Revenue: ₹9,029
   - Total Customers: 2
   - Recent Transactions: Shows both sales

5. **Generate Report**:
   - Go to Sales History
   - Download Excel with transactions

## 🔐 Security Notes

- ✅ Input validation using Pydantic
- ✅ SQL injection prevention via SQLAlchemy ORM
- ✅ CORS headers configured
- ✅ Error handling with appropriate HTTP status codes

## 📝 Notes

- Database auto-initializes on first API startup
- All calculations are done server-side for accuracy
- Timestamps are in UTC format
- Phone numbers are optional during customer creation
- Bill numbers are unique and cannot be duplicated

## 🤝 Support

For issues or questions:
1. Check the Troubleshooting section
2. Review API documentation at `/docs`
3. Check database file exists at `data/ledger.db`

## 📄 License

This is a custom business application for wholesale poultry transaction management.

## ✨ Version

**Smart Digital Ledger v1.0.0**
- Production-ready
- Fully tested
- Documentation complete

---

**Happy Ledgering! 📚✨**
