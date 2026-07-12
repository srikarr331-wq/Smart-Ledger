# 🚀 Setup Guide - Smart Digital Ledger

Complete step-by-step guide to set up and run the application.

## ✅ Pre-requisites

- Python 3.8 or higher
- Git (optional)
- Terminal/Command Prompt
- ~500MB free disk space

## 📋 Installation Steps

### Step 1: Open Terminal/Command Prompt

**On Windows:**
1. Press `Win + R`
2. Type `cmd` and press Enter
3. Navigate to project folder:
   ```bash
   cd Desktop\Smart-Ledger\Smart-Ledger
   ```

### Step 2: Create Virtual Environment (Recommended)

```bash
python -m venv venv
```

Activate the virtual environment:

**On Windows:**
```bash
venv\Scripts\activate
```

**On macOS/Linux:**
```bash
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `fastapi==0.104.1` - Backend framework
- `uvicorn==0.24.0` - ASGI server
- `sqlalchemy==2.0.23` - ORM
- `pydantic==2.5.0` - Validation
- `streamlit==1.28.1` - Frontend
- `requests==2.31.0` - HTTP client
- `pandas==2.1.1` - Data processing
- `openpyxl==3.11.0` - Excel export

⏳ This may take 2-5 minutes.

### Step 4: Verify Installation

Check if all packages are installed:

```bash
pip list
```

You should see FastAPI, Streamlit, SQLAlchemy, etc.

## 🎯 Running the Application

### Terminal 1: Start Backend (FastAPI)

```bash
python -m uvicorn api.main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
✅ Database initialized
```

**API Available at:**
- Main API: http://127.0.0.1:8000
- API Docs: http://127.0.0.1:8000/docs ← **Important!**
- Alternative Docs: http://127.0.0.1:8000/redoc

### Terminal 2: Start Frontend (Streamlit)

Open a **new terminal** in the same directory:

```bash
# If using virtual environment, activate it first
# On Windows: venv\Scripts\activate
# On macOS/Linux: source venv/bin/activate

streamlit run app.py
```

You should see:
```
  You can now view your Streamlit app in your browser.
  Local URL: http://localhost:8501
```

Browser will open automatically at: **http://localhost:8501**

## 🎮 Using the Application

### 1. Dashboard (Home Page)
- Displays real-time metrics
- Shows today's revenue
- Lists recent transactions
- Shows top customers

### 2. Sales Entry
- Click **💰 Sales Entry**
- Add new transaction:
  - Bill Number: BILL001
  - Customer: Select from list
  - Weight: 35.40 kg
  - Rate: 135 ₹/kg
  - Total: Auto-calculated as 4,779 ₹
- Click **💾 Save Sale**

### 3. Customer Management
- Click **👥 Customer Management**
- Add new customer:
  - Name: Your Customer Name
  - Phone: (optional) Phone number
  - Click **➕ Add Customer**
- View all customers in "View Customers" tab

### 4. Sales History
- Click **📊 Sales History**
- Filter by customer or date range
- View all transactions
- **Download Excel** to export data

### 5. Reports
- Click **📈 Reports**
- View daily, monthly reports
- Analyze top customers
- Export data

## 🧪 Test the Application

### Quick Test

1. **Create a Customer**
   - Go to Customer Management → Add Customer
   - Name: "Test Customer"
   - Click Add

2. **Create a Sale**
   - Go to Sales Entry
   - Bill No: TEST001
   - Customer: Test Customer
   - Weight: 50
   - Rate: 100
   - Total: Should show 5,000 ₹
   - Save

3. **View on Dashboard**
   - Go to Dashboard
   - Should show: Revenue ₹5,000, 1 Transaction

4. **Export Data**
   - Go to Sales History
   - Download Excel

### API Test (Using Swagger Docs)

1. Open http://127.0.0.1:8000/docs
2. You'll see Swagger UI with all endpoints
3. Try these:
   - **POST /customers** - Create customer
   - **GET /customers** - List customers
   - **POST /sales** - Create sale
   - **GET /dashboard** - View metrics

## 🐛 Troubleshooting

### Issue: "API Connection Failed"

**Solution:**
```bash
# Make sure backend is running in first terminal
# Port 8000 should be in use
# Try: http://127.0.0.1:8000/health
```

### Issue: "Port 8000 is already in use"

**Solution:**
```bash
# Use different port
python -m uvicorn api.main:app --reload --port 8001
# Then update Frontend to use: http://127.0.0.1:8001
```

### Issue: "ModuleNotFoundError"

**Solution:**
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Issue: Database Error

**Solution:**
```bash
# Delete old database and restart
# Windows: del data\ledger.db
# macOS/Linux: rm data/ledger.db
# Then restart the API
```

### Issue: Streamlit won't start

**Solution:**
```bash
# Clear Streamlit cache
streamlit cache clear

# Then run again
streamlit run app.py
```

## 📊 Project Structure Explanation

```
smart-ledger/
├── api/                      # FastAPI Backend
│   ├── __init__.py          # Package init
│   ├── main.py              # FastAPI app setup
│   ├── database.py          # Database config
│   ├── models.py            # Database models (Customer, Sale)
│   ├── schemas.py           # Pydantic validation schemas
│   ├── customers.py         # Customer endpoints
│   ├── sales.py             # Sales endpoints
│   └── dashboard.py         # Dashboard analytics
│
├── data/                     # Database folder
│   └── ledger.db           # SQLite database (auto-created)
│
├── app.py                    # Streamlit frontend
├── requirements.txt          # Python dependencies
├── README.md                 # Full documentation
└── SETUP_GUIDE.md           # This file
```

## 📚 API Endpoints Reference

### Customer Endpoints
```
POST   /customers              Create customer
GET    /customers              List all customers
GET    /customers/{id}         Get customer details
PUT    /customers/{id}         Update customer
DELETE /customers/{id}         Delete customer
GET    /customers/{id}/history Get customer transaction history
```

### Sales Endpoints
```
POST   /sales                  Create sale (auto-calculates total)
GET    /sales                  List sales (with filters)
GET    /sales/{id}             Get sale details
PUT    /sales/{id}             Update sale
DELETE /sales/{id}             Delete sale
GET    /sales/today/           Get today's sales
```

### Dashboard Endpoints
```
GET    /dashboard                       Dashboard metrics
GET    /dashboard/recent-transactions   Recent sales
GET    /dashboard/daily-revenue/{date}  Daily analytics
GET    /dashboard/top-customers         Top customers
GET    /dashboard/weekly-summary        Weekly stats
```

## 🔐 Security Features

✅ Input validation via Pydantic  
✅ SQL injection prevention (SQLAlchemy ORM)  
✅ CORS enabled for frontend  
✅ Proper error handling  
✅ HTTP status codes  

## 💡 Tips & Tricks

### Speed Up Development
```bash
# Keep terminal windows tidy - use separate terminals
# Terminal 1: Backend (uvicorn)
# Terminal 2: Frontend (streamlit)
# Terminal 3: Git/File operations
```

### Test API with Browser
```
Visit: http://127.0.0.1:8000/docs
Interactive API testing without code!
```

### Export to Excel
```
Sales History → Select date range → Download Excel button
Creates professional Excel file with all data
```

### Backup Data
```bash
# Database is in: data/ledger.db
# Backup by copying this file
# You can also export to Excel from the app
```

## 🚀 Production Deployment

For production use:

1. **Database**: Switch from SQLite to PostgreSQL
2. **Hosting**: Use Heroku, AWS, or DigitalOcean
3. **Security**: Add authentication (JWT)
4. **Frontend**: Deploy Streamlit to Streamlit Cloud
5. **Backend**: Deploy FastAPI to cloud (Docker recommended)

## 📞 Getting Help

### Check Documentation
- Read: `README.md` (full documentation)
- Read: This file (setup guide)

### API Testing
- Open: http://127.0.0.1:8000/docs
- Try each endpoint interactively

### Check Logs
- Backend logs in terminal 1
- Frontend logs in terminal 2
- Database logs in `data/ledger.db`

## ✨ Next Steps

1. ✅ Follow installation steps
2. ✅ Run backend and frontend
3. ✅ Create test customer and sale
4. ✅ Explore all features
5. ✅ Start entering your actual data!

## 📝 Notes

- Database is auto-created on first run
- All calculations are server-side (accurate)
- No data is lost - it's stored in SQLite
- You can run the app from VS Code terminal
- Keep both terminals running while using the app

---

**Congratulations! You're ready to use Smart Digital Ledger! 🎉**

**Next: Run the application and start entering transactions!**
