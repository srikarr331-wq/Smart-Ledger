"""
Smart Digital Ledger - Streamlit Frontend
Beautiful UI for wholesale poultry business transaction management
"""

import streamlit as st
import requests
import pandas as pd
from datetime import datetime, date, timedelta
import json
import altair as alt

# Configure Streamlit page
st.set_page_config(
    page_title="Smart Digital Ledger",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API base URL
API_URL = "http://127.0.0.1:8000"

# Custom CSS for enhanced styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        font-weight: bold;
        margin-bottom: 10px;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .success-message {
        background-color: #d4edda;
        color: #155724;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .error-message {
        background-color: #f8d7da;
        color: #721c24;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    </style>
""", unsafe_allow_html=True)


# ============ UTILITY FUNCTIONS ============

def check_api_connection():
    """Check if API is running"""
    try:
        response = requests.get(f"{API_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False


def get_dashboard_metrics():
    """Fetch dashboard metrics from API"""
    try:
        response = requests.get(f"{API_URL}/dashboard", timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None


def get_customers():
    """Fetch all customers from API"""
    try:
        response = requests.get(f"{API_URL}/customers?limit=1000", timeout=5)
        if response.status_code == 200:
            return response.json()
        return []
    except:
        return []


def create_customer(name: str, phone: str = None):
    """Create a new customer via API"""
    try:
        payload = {"name": name, "phone": phone}
        response = requests.post(f"{API_URL}/customers", json=payload, timeout=5)
        if response.status_code == 201:
            return True, response.json()
        else:
            return False, response.json().get("detail", "Error creating customer")
    except Exception as e:
        return False, str(e)


def create_sale(bill_no: str, customer_id: int, weight: float, rate: float, paid_amount: float = 0.0, sale_date: date = None):
    """Create a new sale via API"""
    try:
        payload = {
            "bill_no": bill_no,
            "customer_id": customer_id,
            "weight": weight,
            "rate": rate,
            "paid_amount": paid_amount
        }
        if sale_date:
            payload["sale_date"] = str(sale_date)
        
        response = requests.post(f"{API_URL}/sales", json=payload, timeout=5)
        if response.status_code == 201:
            return True, response.json()
        else:
            return False, response.json().get("detail", "Error creating sale")
    except Exception as e:
        return False, str(e)


def get_sales(customer_id: int = None, start_date: date = None, end_date: date = None):
    """Fetch sales from API with optional filters"""
    try:
        params = {"limit": 1000}
        if customer_id:
            params["customer_id"] = customer_id
        if start_date:
            params["start_date"] = str(start_date)
        if end_date:
            params["end_date"] = str(end_date)
        
        response = requests.get(f"{API_URL}/sales", params=params, timeout=5)
        if response.status_code == 200:
            return response.json()
        return []
    except:
        return []


def get_recent_transactions():
    """Fetch recent transactions from API"""
    try:
        response = requests.get(f"{API_URL}/dashboard/recent-transactions?limit=10", timeout=5)
        if response.status_code == 200:
            return response.json()
        return []
    except:
        return []


def get_top_customers(days: int = 30):
    """Fetch top customers from API"""
    try:
        response = requests.get(f"{API_URL}/dashboard/top-customers?limit=10&days={days}", timeout=5)
        if response.status_code == 200:
            return response.json()
        return []
    except:
        return []


def get_top_due_customers():
    """Fetch top customers with the highest outstanding dues"""
    try:
        response = requests.get(f"{API_URL}/dashboard/top-dues?limit=10", timeout=5)
        if response.status_code == 200:
            return response.json()
        return []
    except:
        return []


def get_customer_due_summaries(search: str = None):
    """Fetch due summaries for customers"""
    try:
        params = {"limit": 1000}
        if search:
            params["search"] = search
        response = requests.get(f"{API_URL}/customers/dues", params=params, timeout=5)
        if response.status_code == 200:
            return response.json()
        return []
    except:
        return []


def get_customer_dues(customer_id: int):
    """Fetch due summary for a specific customer"""
    try:
        response = requests.get(f"{API_URL}/customers/{customer_id}/dues", timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None


def get_payments(customer_id: int = None, sale_id: int = None):
    """Fetch payment history with optional filters"""
    try:
        params = {"limit": 1000}
        if customer_id:
            params["customer_id"] = customer_id
        if sale_id:
            params["sale_id"] = sale_id
        response = requests.get(f"{API_URL}/payments", params=params, timeout=5)
        if response.status_code == 200:
            return response.json()
        return []
    except:
        return []


def create_payment(customer_id: int, sale_id: int, amount_paid: float, payment_date: date = None, notes: str = None):
    """Create a new payment via API"""
    try:
        payload = {
            "customer_id": customer_id,
            "sale_id": sale_id,
            "amount_paid": amount_paid
        }
        if payment_date:
            payload["payment_date"] = str(payment_date)
        if notes:
            payload["notes"] = notes

        response = requests.post(f"{API_URL}/payments", json=payload, timeout=5)
        if response.status_code == 201:
            return True, response.json()
        return False, response.json().get("detail", "Error recording payment")
    except Exception as e:
        return False, str(e)


def delete_sale(sale_id: int):
    """Delete a sale via API"""
    try:
        response = requests.delete(f"{API_URL}/sales/{sale_id}", timeout=5)
        if response.status_code == 200:
            return True, "Sale deleted successfully"
        else:
            return False, response.json().get("detail", "Error deleting sale")
    except Exception as e:
        return False, str(e)


def delete_customer(customer_id: int):
    """Delete a customer and their related info via API"""
    try:
        response = requests.delete(f"{API_URL}/customers/{customer_id}", timeout=5)
        if response.status_code == 200:
            return True, response.json().get("message", "Customer deleted successfully")
        return False, response.json().get("detail", "Error deleting customer")
    except Exception as e:
        return False, str(e)


def get_sale(sale_id: int):
    """Fetch a single sale by ID from the API"""
    try:
        response = requests.get(f"{API_URL}/sales/{sale_id}", timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None


def update_sale(sale_id: int, payload: dict):
    """Update a sale via API"""
    try:
        response = requests.put(f"{API_URL}/sales/{sale_id}", json=payload, timeout=5)
        if response.status_code == 200:
            return True, response.json()
        return False, response.json().get("detail", "Error updating sale")
    except Exception as e:
        return False, str(e)


def get_daily_revenue(day_date: date):
    """Fetch daily revenue from API"""
    try:
        response = requests.get(f"{API_URL}/dashboard/daily-revenue/{day_date}", timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None


def export_to_excel(sales_data: list, filename: str = "sales_export.xlsx"):
    """Export sales data to Excel or fallback to CSV if openpyxl is unavailable"""
    df = pd.DataFrame(sales_data)
    try:
        # Create Excel file in memory
        from io import BytesIO
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Sales')
        output.seek(0)
        return output, "excel"
    except ModuleNotFoundError:
        st.warning("openpyxl is not installed. Exporting to CSV instead.")
        try:
            csv_data = df.to_csv(index=False)
            return csv_data.encode("utf-8"), "csv"
        except Exception as csv_error:
            st.error(f"Error exporting to CSV: {csv_error}")
            return None, None
    except Exception as e:
        st.error(f"Error exporting to Excel: {str(e)}")
        return None, None


# ============ MAIN APPLICATION ============

def main():
    """Main Streamlit application"""
    
    # Check API connection
    if not check_api_connection():
        st.error("❌ API Connection Failed")
        st.warning("Please ensure FastAPI backend is running on http://127.0.0.1:8000")
        st.info("To start the API, run: `python -m uvicorn api.main:app --reload`")
        return
    
    # Sidebar navigation
    st.sidebar.title("📚 Smart Digital Ledger")
    st.sidebar.markdown("---")
    
    page = st.sidebar.radio(
        "Navigation",
        [
            "🏠 Dashboard",
            "💰 Sales Entry",
            "👥 Customer Management",
            "📊 Sales History",
            "💳 Due Management",
            "📈 Reports"
        ]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.info("🔧 Wholesale Poultry Business\nTransaction Management System")
    
    # ============ PAGE: DASHBOARD ============
    if page == "🏠 Dashboard":
        st.markdown('<div class="main-header">📊 Dashboard</div>', unsafe_allow_html=True)
        
        # Fetch metrics
        metrics = get_dashboard_metrics()
        
        if metrics:
            # Display key metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    "Today's Revenue",
                    f"₹ {metrics['today_revenue']:,.2f}",
                    delta=None
                )
            
            with col2:
                st.metric(
                    "Total Revenue",
                    f"₹ {metrics['total_revenue']:,.2f}",
                    delta=None
                )
            
            with col3:
                st.metric(
                    "Total Weight",
                    f"{metrics['total_weight_sold']:,.2f} kg",
                    delta=None
                )
            
            with col4:
                st.metric(
                    "Total Customers",
                    metrics['total_customers'],
                    delta=None
                )
            
            st.markdown("---")
            
            # Recent transactions
            st.subheader("📝 Recent Transactions")
            recent = get_recent_transactions()
            if recent:
                df_recent = pd.DataFrame(recent)
                df_recent = df_recent[['bill_no', 'customer_name', 'weight', 'rate', 'total_amount', 'sale_date']]
                df_recent.columns = ['Bill No', 'Customer', 'Weight (kg)', 'Rate (₹/kg)', 'Total (₹)', 'Date']
                st.dataframe(df_recent, use_container_width=True, hide_index=True)
            else:
                st.info("No recent transactions")
            
            st.markdown("---")
            
            # Top customers
            st.subheader("⭐ Top Customers (Last 30 Days)")
            top_customers = get_top_customers()
            if top_customers:
                df_top = pd.DataFrame(top_customers)
                df_top = df_top[['customer_name', 'transaction_count', 'total_weight', 'total_revenue']]
                df_top.columns = ['Customer', 'Transactions', 'Weight (kg)', 'Revenue (₹)']
                st.dataframe(df_top, use_container_width=True, hide_index=True)
            else:
                st.info("No customer data available")
        
            # Charts: Weekly summary, Monthly daily revenue, Top customers chart with controls
            try:
                # Controls for charts
                ctrl_col1, ctrl_col2 = st.columns([2,1])
                with ctrl_col1:
                    sel_month = st.selectbox("Month", list(range(1,13)), index=datetime.today().month-1, format_func=lambda m: datetime(2000, m, 1).strftime('%B'))
                    sel_year = st.number_input("Year", min_value=2020, max_value=2100, value=datetime.today().year)
                with ctrl_col2:
                    week_chart_type = st.selectbox("Weekly chart type", ["Line", "Bar"], index=0)
                    month_chart_type = st.selectbox("Monthly chart type", ["Area+Line", "Line", "Bar"], index=0)

                # Weekly summary
                resp_week = requests.get(f"{API_URL}/dashboard/weekly-summary", timeout=5)
                st.caption(f"Weekly API status: {resp_week.status_code}")
                if resp_week.status_code == 200:
                    week = resp_week.json()
                    daily = week.get('daily_breakdown', {})
                    st.caption(f"Weekly items: {len(daily) if isinstance(daily, dict) else 0}")
                    if daily:
                        df_week = pd.DataFrame([
                            {"day": k, "revenue": v['revenue'], "transactions": v['transactions']}
                            for k, v in daily.items()
                        ])
                        df_week['day_index'] = pd.Categorical(df_week['day'], categories=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"], ordered=True)
                        df_week = df_week.sort_values('day_index')

                        c1, c2 = st.columns(2)
                        with c1:
                            st.subheader("Weekly Revenue")
                            if week_chart_type == "Line":
                                ch = alt.Chart(df_week).mark_line(point=True).encode(x=alt.X('day:N', sort=list(df_week['day'])), y='revenue:Q', tooltip=['day', 'revenue', 'transactions']).properties(height=220)
                            else:
                                ch = alt.Chart(df_week).mark_bar().encode(x=alt.X('day:N', sort=list(df_week['day'])), y='revenue:Q', tooltip=['day', 'revenue', 'transactions']).properties(height=220)
                            st.altair_chart(ch, use_container_width=True)
                        with c2:
                            st.subheader("Weekly Transactions")
                            ch2 = alt.Chart(df_week).mark_bar().encode(x=alt.X('day:N', sort=list(df_week['day'])), y='transactions:Q', tooltip=['day', 'transactions']).properties(height=220)
                            st.altair_chart(ch2, use_container_width=True)

                # Monthly daily revenue for selected month/year
                resp_month = requests.get(f"{API_URL}/dashboard/monthly-revenue/{sel_year}/{sel_month}", timeout=5)
                st.caption(f"Monthly API status: {resp_month.status_code}")
                if resp_month.status_code == 200:
                    month_data = resp_month.json()
                    daily_break = month_data.get('daily_breakdown', {})
                    st.caption(f"Monthly items: {len(daily_break) if isinstance(daily_break, dict) else 0}")
                    if daily_break:
                        df_month = pd.DataFrame([
                            {"date": k, "revenue": v['revenue'], "transactions": v['transactions']}
                            for k, v in daily_break.items()
                        ])
                        df_month['date'] = pd.to_datetime(df_month['date'])
                        df_month = df_month.sort_values('date')
                        st.subheader(f"Daily Revenue - {datetime(sel_year, sel_month, 1).strftime('%B %Y')}")
                        if month_chart_type == "Area+Line":
                            area = alt.Chart(df_month).mark_area(opacity=0.3).encode(x=alt.X('date:T', title='Date'), y=alt.Y('revenue:Q', title='Revenue (₹)'), tooltip=['date', 'revenue', 'transactions']).properties(height=240)
                            line = alt.Chart(df_month).mark_line(color='#1f77b4').encode(x='date:T', y='revenue:Q')
                            st.altair_chart(area + line, use_container_width=True)
                        elif month_chart_type == "Line":
                            chm = alt.Chart(df_month).mark_line(point=True).encode(x='date:T', y='revenue:Q', tooltip=['date', 'revenue', 'transactions']).properties(height=240)
                            st.altair_chart(chm, use_container_width=True)
                        else:
                            chm = alt.Chart(df_month).mark_bar().encode(x='date:T', y='revenue:Q', tooltip=['date', 'revenue', 'transactions']).properties(height=240)
                            st.altair_chart(chm, use_container_width=True)

                # Top customers chart
                if top_customers:
                    df_top_chart = pd.DataFrame(top_customers)
                    df_top_chart = df_top_chart.sort_values('total_revenue', ascending=True)
                    bar = alt.Chart(df_top_chart).mark_bar().encode(x=alt.X('total_revenue:Q', title='Revenue (₹)'), y=alt.Y('customer_name:N', sort='-x', title='Customer'), tooltip=['customer_name', 'total_revenue', 'transaction_count']).properties(height=300)
                    st.subheader('Top Customers (Revenue)')
                    st.altair_chart(bar, use_container_width=True)
            except Exception as e:
                st.error(f"Error loading charts: {e}")
        else:
            st.error("Failed to fetch dashboard metrics")
    
    # ============ PAGE: SALES ENTRY ============
    elif page == "💰 Sales Entry":
        st.markdown('<div class="main-header">💳 New Sale Entry</div>', unsafe_allow_html=True)
        
        # Fetch customers for dropdown
        customers = get_customers()
        if not customers:
            st.warning("⚠️ No customers found. Please add customers first in Customer Management.")
            return
        
        customer_dict = {c['id']: c['name'] for c in customers}
        
        # Create form
        with st.form(key="sale_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            
            with col1:
                bill_no = st.text_input(
                    "Bill Number",
                    placeholder="e.g., BILL001",
                    help="Unique bill number for this transaction"
                )
                
                selected_customer = st.selectbox(
                    "Customer Name",
                    options=list(customer_dict.keys()),
                    format_func=lambda x: customer_dict[x]
                )
                
                weight_raw = st.text_input(
                    "Weight (kg)",
                    placeholder="Enter weight in kg",
                    help="Weight in kilograms"
                )
                weight = None
                weight_error = None
                if weight_raw:
                    try:
                        weight = float(weight_raw.replace(',', '').strip())
                        if weight <= 0:
                            weight_error = "Weight must be greater than 0"
                    except ValueError:
                        weight_error = "Enter a valid numeric weight"
            
            with col2:
                rate_raw = st.text_input(
                    "Rate (₹ per kg)",
                    placeholder="Enter rate in ₹ per kg",
                    help="Rate in ₹ per kilogram"
                )
                rate = None
                rate_error = None
                if rate_raw:
                    try:
                        rate = float(rate_raw.replace(',', '').strip())
                        if rate <= 0:
                            rate_error = "Rate must be greater than 0"
                    except ValueError:
                        rate_error = "Enter a valid numeric rate"
                
                paid_amount_raw = st.text_input(
                    "Paid Amount (₹) (optional)",
                    placeholder="Leave blank if unpaid",
                    help="Enter amount paid at the time of sale, or leave blank if not paid"
                )
                
                sale_date = st.date_input(
                    "Sale Date",
                    value=datetime.today(),
                    help="Date of the transaction"
                )

                paid_amount = 0.0
                paid_amount_error = None
                if paid_amount_raw:
                    try:
                        paid_amount = float(paid_amount_raw.replace(',', '').strip())
                        if paid_amount < 0:
                            paid_amount_error = "Paid amount cannot be negative"
                    except ValueError:
                        paid_amount_error = "Enter a valid numeric paid amount"

                # Calculate and display total
                if weight is not None and rate is not None and weight_error is None and rate_error is None:
                    total_amount = round(weight * rate, 2)
                    if paid_amount_error is None:
                        due_amount = max(round(total_amount - paid_amount, 2), 0.0)
                    else:
                        due_amount = max(round(total_amount - 0.0, 2), 0.0)

                    st.metric(
                        "Total Amount",
                        f"₹ {total_amount:,.2f}",
                        help=f"{weight} × {rate} = {total_amount}"
                    )
                    st.metric(
                        "Due Amount",
                        f"₹ {due_amount:,.2f}",
                        help="Total amount minus paid amount"
                    )

                if paid_amount_error:
                    st.error(f"❌ {paid_amount_error}")
                if weight_error:
                    st.error(f"❌ {weight_error}")
                if rate_error:
                    st.error(f"❌ {rate_error}")
            
            # Submit button
            submitted = st.form_submit_button(
                "💾 Save Sale",
                use_container_width=True,
                type="primary"
            )

            if submitted:
                if not bill_no:
                    st.error("❌ Bill number is required")
                elif weight is None or weight <= 0:
                    st.error("❌ Weight must be greater than 0")
                elif rate is None or rate <= 0:
                    st.error("❌ Rate must be greater than 0")
                elif paid_amount_error:
                    st.error(f"❌ {paid_amount_error}")
                elif weight_error or rate_error:
                    # Errors already displayed above
                    pass
                else:
                    success, result = create_sale(
                        bill_no=bill_no,
                        customer_id=selected_customer,
                        weight=weight,
                        rate=rate,
                        paid_amount=paid_amount,
                        sale_date=sale_date
                    )

                    if success:
                        st.success(f"✅ Sale created successfully!")
                        st.markdown(f"""
                        **Transaction Details:**
                        - Bill No: {bill_no}
                        - Customer: {customer_dict[selected_customer]}
                        - Weight: {weight} kg
                        - Rate: ₹{rate:.2f} per kg
                        - Paid: ₹{paid_amount:.2f}
                        - Total: ₹{result['total_amount']:.2f}
                        - Due: ₹{result['due_amount']:.2f}
                        """)
                    else:
                        st.error(f"❌ Error: {result}")
        
        st.markdown("---")
        
        # Recent sales entry
        st.subheader("📋 Today's Entries")
        today_sales = get_daily_revenue(datetime.today().date())
        if today_sales and today_sales['transactions']:
            df_today = pd.DataFrame([
                {
                    'Bill No': t['bill_no'],
                    'Customer': t['customer'],
                    'Weight (kg)': t['weight'],
                    'Rate (₹/kg)': t['rate'],
                    'Total (₹)': t['total_amount']
                }
                for t in today_sales['transactions']
            ])
            st.dataframe(df_today, use_container_width=True, hide_index=True)
        else:
            st.info("📝 No transactions today yet")
    
    # ============ PAGE: CUSTOMER MANAGEMENT ============
    elif page == "👥 Customer Management":
        st.markdown('<div class="main-header">👥 Customers</div>', unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["Add Customer", "View Customers"])
        
        # Tab 1: Add Customer
        with tab1:
            with st.form(key="customer_form", clear_on_submit=True):
                col1, col2 = st.columns(2)
                
                with col1:
                    customer_name = st.text_input(
                        "Customer Name",
                        placeholder="e.g., Raj Poultry Store",
                        help="Full name of the customer"
                    )
                
                with col2:
                    phone_number = st.text_input(
                        "Phone Number",
                        placeholder="e.g., 9876543210",
                        help="Contact number (optional)"
                    )
                
                submitted = st.form_submit_button(
                    "➕ Add Customer",
                    use_container_width=True,
                    type="primary"
                )
                
                if submitted:
                    if not customer_name:
                        st.error("❌ Customer name is required")
                    else:
                        success, result = create_customer(
                            name=customer_name,
                            phone=phone_number if phone_number else None
                        )
                        
                        if success:
                            st.success(f"✅ Customer '{customer_name}' added successfully!")
                        else:
                            st.error(f"❌ Error: {result}")
        
        # Tab 2: View Customers
        with tab2:
            customers = get_customers()
            
            if customers:
                df_customers = pd.DataFrame([
                    {
                        'ID': c['id'],
                        'Name': c['name'],
                        'Phone': c['phone'] if c['phone'] else '-',
                        'Created': c['created_at'][:10]
                    }
                    for c in customers
                ])
                st.dataframe(df_customers, use_container_width=True, hide_index=True)
                st.caption(f"Total Customers: {len(customers)}")

                st.markdown("---")
                st.subheader("🗑️ Delete Customer and their sales")
                customer_options = [f"{c['id']} | {c['name']}" for c in customers]
                selected_customer_to_delete = st.selectbox(
                    "Select a customer to delete",
                    options=["Select a customer"] + customer_options
                )
                if st.button("Delete Customer"):
                    if selected_customer_to_delete == "Select a customer":
                        st.error("❌ Choose a customer first.")
                    else:
                        delete_id = int(selected_customer_to_delete.split("|")[0].strip())
                        success, message = delete_customer(delete_id)
                        if success:
                            st.success(f"✅ {message}")
                            if hasattr(st, "experimental_rerun"):
                                st.experimental_rerun()
                        else:
                            st.error(f"❌ {message}")
            else:
                st.info("📌 No customers found. Add a customer to get started!")
    
    # ============ PAGE: SALES HISTORY ============
    elif page == "📊 Sales History":
        st.markdown('<div class="main-header">📊 Sales History</div>', unsafe_allow_html=True)
        
        # Filters
        col1, col2, col3 = st.columns(3)
        
        with col1:
            customers = get_customers()
            customer_dict = {c['id']: c['name'] for c in customers}
            customer_dict[0] = "All Customers"
            
            selected_customer = st.selectbox(
                "Filter by Customer",
                options=[0] + [c['id'] for c in customers],
                format_func=lambda x: customer_dict.get(x, "Unknown")
            )
        
        with col2:
            start_date = st.date_input("Start Date", value=date.today() - timedelta(days=30))
        
        with col3:
            end_date = st.date_input("End Date", value=date.today())
        
        # Fetch sales
        sales_data = get_sales(
            customer_id=selected_customer if selected_customer != 0 else None,
            start_date=start_date,
            end_date=end_date
        )
        
        if sales_data:
            df_sales = pd.DataFrame([
                {
                    'ID': s['id'],
                    'Bill No': s['bill_no'],
                    'Customer': s['customer']['name'],
                    'Weight (kg)': s['weight'],
                    'Rate (₹/kg)': s['rate'],
                    'Total (₹)': s['total_amount'],
                    'Paid (₹)': s.get('paid_amount', 0.0),
                    'Due (₹)': s.get('due_amount', 0.0),
                    'Date': s['sale_date']
                }
                for s in sales_data
            ])
            
            # Display statistics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Revenue", f"₹ {df_sales['Total (₹)'].sum():,.2f}")
            with col2:
                st.metric("Total Weight", f"{df_sales['Weight (kg)'].sum():,.2f} kg")
            with col3:
                st.metric("Total Transactions", len(df_sales))
            
            st.markdown("---")
            
            # Display sales table
            st.subheader("📋 Transactions")
            st.dataframe(df_sales, use_container_width=True, hide_index=True)

            st.markdown("---")
            st.subheader("✏️ Edit sale entry")

            # Provide an edit form for a single sale from the current view
            edit_exact_date = st.date_input("Exact Sale Date for editing", value=date.today())
            edit_sales = [
                s for s in sales_data
                if s['sale_date'] == str(edit_exact_date)
            ]
            edit_options = [
                f"{s['id']} | {s['bill_no']} | {s['customer']['name']} | {s['sale_date']}"
                for s in edit_sales
            ]

            if not edit_options:
                st.warning(f"No sales available for {edit_exact_date}. Adjust the filter or select a different date.")

            if edit_options:
                edit_choice = st.selectbox("Select a sale to edit", options=["Select a sale"] + edit_options)
                if edit_choice and edit_choice != "Select a sale":
                    edit_id = int(edit_choice.split("|")[0].strip())
                    sale_obj = get_sale(edit_id)
                    if sale_obj:
                        # Prefill editable fields
                        col1, col2 = st.columns(2)
                        with col1:
                            edit_bill = st.text_input("Bill Number", value=sale_obj.get('bill_no', ''))
                            edit_weight_raw = st.text_input("Weight (kg)", value=str(sale_obj.get('weight', '')))
                            edit_rate_raw = st.text_input("Rate (₹ per kg)", value=str(sale_obj.get('rate', '')))
                        with col2:
                            customers = get_customers()
                            cust_map = {c['id']: c['name'] for c in customers}
                            cust_map[0] = "Unknown"
                            edit_customer = st.selectbox(
                                "Customer",
                                options=[c['id'] for c in customers],
                                format_func=lambda x: cust_map.get(x, "Unknown"),
                                index=[i for i,c in enumerate(customers) if c['id']==sale_obj.get('customer_id')][0] if customers else 0
                            )
                            edit_paid_raw = st.text_input("Paid Amount (₹)", value=str(sale_obj.get('paid_amount', 0.0)))
                            edit_date = st.date_input("Exact Sale Date", value=datetime.fromisoformat(sale_obj.get('sale_date')).date() if sale_obj.get('sale_date') else date.today())

                        edit_weight = None
                        edit_rate = None
                        edit_paid = None
                        edit_errors = []
                        try:
                            edit_weight = float(edit_weight_raw.replace(',', '').strip())
                            if edit_weight <= 0:
                                edit_errors.append("Weight must be greater than 0")
                        except Exception:
                            edit_errors.append("Enter a valid numeric weight")

                        try:
                            edit_rate = float(edit_rate_raw.replace(',', '').strip())
                            if edit_rate <= 0:
                                edit_errors.append("Rate must be greater than 0")
                        except Exception:
                            edit_errors.append("Enter a valid numeric rate")

                        try:
                            edit_paid = float(edit_paid_raw.replace(',', '').strip())
                            if edit_paid < 0:
                                edit_errors.append("Paid amount cannot be negative")
                        except Exception:
                            edit_errors.append("Enter a valid numeric paid amount")

                        if edit_errors:
                            for e in edit_errors:
                                st.error(f"❌ {e}")

                        if st.button("💾 Save Changes"):
                            if edit_errors:
                                st.error("❌ Fix errors before saving.")
                            else:
                                payload = {
                                    "bill_no": edit_bill,
                                    "customer_id": edit_customer,
                                    "weight": edit_weight,
                                    "rate": edit_rate,
                                    "paid_amount": edit_paid,
                                    "sale_date": str(edit_date)
                                }
                                success, result = update_sale(edit_id, payload)
                                if success:
                                    st.success("✅ Sale updated successfully.")
                                    if hasattr(st, "experimental_rerun"):
                                        st.experimental_rerun()
                                else:
                                    st.error(f"❌ {result}")
                    else:
                        st.error("Unable to load selected sale details.")
            else:
                st.info("No sales available to edit for the selected filters")

            st.markdown("---")
            st.subheader("🗑️ Delete wrong sale entry")

            # Make deletion easier: allow multi-select and delete-all for the currently displayed/filter results
            delete_options = [
                f"{s['id']} | {s['bill_no']} | {s['customer']['name']} | {s['sale_date']}"
                for s in sales_data
            ]

            if delete_options:
                st.caption("Tip: use the filters above (customer / date range) to narrow results before deleting")
                delete_exact_date = st.date_input("Exact Sale Date for deletion", value=date.today())
                date_filtered_sales = [
                    s for s in sales_data
                    if s['sale_date'] == str(delete_exact_date)
                ]
                date_filtered_options = [
                    f"{s['id']} | {s['bill_no']} | {s['customer']['name']} | {s['sale_date']}"
                    for s in date_filtered_sales
                ]
                if not date_filtered_options:
                    st.warning(f"No sales found for {delete_exact_date}. Adjust the filter or select a different date.")
                delete_selected = st.multiselect(
                    "Select sale(s) to delete",
                    options=date_filtered_options,
                    default=[]
                )

                colA, colB = st.columns([3,1])
                with colB:
                    delete_all_displayed = st.checkbox("Delete all displayed entries")

                # Delete selected sales
                if st.button("Delete Selected Sale(s)"):
                    if not delete_selected:
                        st.error("❌ Select at least one sale to delete.")
                    else:
                        deleted = 0
                        errors = []
                        for choice in delete_selected:
                            sid = int(choice.split("|")[0].strip())
                            success, message = delete_sale(sid)
                            if success:
                                deleted += 1
                            else:
                                errors.append(message)

                        if deleted:
                            st.success(f"✅ Deleted {deleted} sale(s).")
                        if errors:
                            st.error(f"Some deletions failed: {'; '.join(errors)}")
                        if hasattr(st, "experimental_rerun"):
                            st.experimental_rerun()

                # Delete all displayed
                if delete_all_displayed and st.button("Delete All Displayed Sales"):
                    sales_to_delete = [
                        s for s in sales_data
                        if s['sale_date'] == str(delete_exact_date)
                    ]
                    if not sales_to_delete:
                        st.error(f"❌ No sales found for {delete_exact_date} to delete.")
                    else:
                        deleted = 0
                        errors = []
                        for s in sales_to_delete:
                            sid = int(s['id'])
                            success, message = delete_sale(sid)
                            if success:
                                deleted += 1
                            else:
                                errors.append(message)

                        if deleted:
                            st.success(f"✅ Deleted {deleted} sale(s) from the current view.")
                        if errors:
                            st.error(f"Some deletions failed: {'; '.join(errors)}")
                        if hasattr(st, "experimental_rerun"):
                            st.experimental_rerun()
            else:
                st.info("No sales available to delete for the selected filters")
            
            # Export option
            col1, col2 = st.columns(2)
            with col1:
                export_file, export_type = export_to_excel(
                    [
                        {
                            'Bill No': s['bill_no'],
                            'Customer': s['customer']['name'],
                            'Weight (kg)': s['weight'],
                            'Rate (₹/kg)': s['rate'],
                            'Total (₹)': s['total_amount'],
                            'Paid (₹)': s.get('paid_amount', 0.0),
                            'Due (₹)': s.get('due_amount', 0.0),
                            'Date': s['sale_date']
                        }
                        for s in sales_data
                    ]
                )
                if export_file is not None:
                    if export_type == "csv":
                        st.download_button(
                            "📥 Download CSV",
                            export_file,
                            file_name="sales_report.csv",
                            mime="text/csv"
                        )
                    else:
                        st.download_button(
                            "📥 Download Excel",
                            export_file,
                            file_name="sales_report.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        )
        else:
            st.info("📌 No sales found for the selected filters")
    
    # ============ PAGE: DUE MANAGEMENT ============
    elif page == "💳 Due Management":
        st.markdown('<div class="main-header">💳 Due Management</div>', unsafe_allow_html=True)

        due_customers = get_customer_due_summaries()

        if due_customers:
            total_due = sum(c['total_due'] for c in due_customers)
            total_due_customers = sum(1 for c in due_customers if c['total_due'] > 0)
            overdue_customers = sum(1 for c in due_customers if c['overdue'])

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Outstanding Due", f"₹ {total_due:,.2f}")
            with col2:
                st.metric("Customers with Due", total_due_customers)
            with col3:
                st.metric("Overdue Customers", overdue_customers)

            st.markdown("---")
            st.subheader("💼 Customer Due Summary")
            df_dues = pd.DataFrame([
                {
                    'Customer': c['customer_name'],
                    'Total Sales (₹)': c['total_sales'],
                    'Paid (₹)': c['total_paid'],
                    'Due (₹)': c['total_due'],
                    'Status': 'Overdue' if c['overdue'] else 'Pending'
                }
                for c in due_customers
            ])
            st.dataframe(df_dues, use_container_width=True, hide_index=True)

            if st.button("📥 Export Due Summary"):
                export_file, export_type = export_to_excel([
                    {
                        'Customer': c['customer_name'],
                        'Total Sales (₹)': c['total_sales'],
                        'Paid (₹)': c['total_paid'],
                        'Due (₹)': c['total_due'],
                        'Status': 'Overdue' if c['overdue'] else 'Pending'
                    }
                    for c in due_customers
                ], filename="due_summary.xlsx")

                if export_file is not None:
                    if export_type == "csv":
                        st.download_button(
                            "Download CSV",
                            export_file,
                            file_name="due_summary.csv",
                            mime="text/csv"
                        )
                    else:
                        st.download_button(
                            "Download Excel",
                            export_file,
                            file_name="due_summary.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        )

        else:
            # Intentionally left blank when there are no outstanding dues
            pass

        st.markdown("---")
        st.subheader("💳 Record Payment")

        customers = get_customers()
        selected_customer = None
        if not customers:
            st.warning("⚠️ Add customers first before recording payments.")
        else:
            customer_dict = {c['id']: c['name'] for c in customers}
            selected_customer = st.selectbox(
                "Select Customer",
                options=[0] + [c['id'] for c in customers],
                format_func=lambda x: "Select a customer" if x == 0 else customer_dict[x]
            )

            customer_due_info = None
            if selected_customer and selected_customer != 0:
                customer_due_info = get_customer_dues(selected_customer)
                raw_sales = get_sales(customer_id=selected_customer)
                customer_sales = [s for s in raw_sales if s.get('due_amount', 0.0) > 0.0]

                if customer_due_info:
                    st.markdown("---")
                    st.subheader("📌 Selected Customer Due")
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Total Sales", f"₹ {customer_due_info['total_sales']:,.2f}")
                    col2.metric("Total Paid", f"₹ {customer_due_info['total_paid']:,.2f}")
                    col3.metric("Total Due", f"₹ {customer_due_info['total_due']:,.2f}")
                    if customer_due_info.get('overdue'):
                        st.warning("This customer has overdue amount due.")
                    else:
                        st.info("Customer has pending dues but no overdue amount.")
                else:
                    st.info("Unable to load due details for the selected customer.")

            if selected_customer and selected_customer != 0:
                if customer_sales:
                    total_due_option = f"0 | TOTAL CUSTOMER DUE | Due ₹{customer_due_info['total_due']:.2f}"
                    sale_options = [
                        f"{s['id']} | {s['bill_no']} | Due ₹{s['due_amount']:.2f}"
                        for s in customer_sales
                    ]
                    selected_sale = st.selectbox("Select Sale to collect payment", options=[total_due_option] + sale_options)
                else:
                    st.info("✅ This customer has no outstanding dues.")
                    selected_sale = "Select a sale"

                amount_paid_raw = st.text_input(
                    "Payment Amount (₹)",
                    placeholder="Enter payment amount",
                    help="Amount being paid against the selected sale"
                )
                amount_paid = None
                amount_paid_error = None
                if amount_paid_raw:
                    try:
                        amount_paid = float(amount_paid_raw.replace(',', '').strip())
                        if amount_paid <= 0:
                            amount_paid_error = "Payment amount must be greater than zero"
                    except ValueError:
                        amount_paid_error = "Enter a valid numeric payment amount"
                payment_date = st.date_input("Payment Date", value=date.today())
                payment_notes = st.text_area("Notes", help="Optional payment notes")

                if st.button("💾 Record Payment"):
                    if not selected_sale or selected_sale == "Select a sale":
                        st.error("❌ Select a sale before recording a payment.")
                    elif amount_paid is None:
                        st.error("❌ Enter a payment amount greater than zero.")
                    elif amount_paid_error:
                        st.error(f"❌ {amount_paid_error}")
                    else:
                        sale_id = int(selected_sale.split("|")[0].strip())

                        success, result = create_payment(
                            customer_id=selected_customer,
                            sale_id=sale_id,
                            amount_paid=amount_paid,
                            payment_date=payment_date,
                            notes=payment_notes
                        )
                        if success:
                            st.success("✅ Payment recorded successfully.")
                        else:
                            st.error(f"❌ {result}")

            else:
                st.info("Select a customer to view their outstanding sales and record payments.")

        st.markdown("---")
        st.subheader("📜 Payment History")
        payment_history = get_payments(customer_id=selected_customer if selected_customer and selected_customer != 0 else None)
        if payment_history:
            df_payments = pd.DataFrame([
                {
                    'Payment ID': p['id'],
                    'Customer ID': p['customer_id'],
                    'Sale ID': p['sale_id'],
                    'Amount Paid (₹)': p['amount_paid'],
                    'Date': p['payment_date'],
                    'Notes': p.get('notes', '-')
                }
                for p in payment_history
            ])
            st.dataframe(df_payments, use_container_width=True, hide_index=True)
        else:
            st.info("No payment history available yet.")

    # ============ PAGE: REPORTS ============
    elif page == "📈 Reports":
        st.markdown('<div class="main-header">📈 Reports</div>', unsafe_allow_html=True)
        
        tab1, tab2, tab3 = st.tabs(["Daily Report", "Monthly Report", "Top Customers"])
        
        # Tab 1: Daily Report
        with tab1:
            st.subheader("📅 Daily Report")
            selected_date = st.date_input("Select Date", value=date.today())
            
            daily_data = get_daily_revenue(selected_date)
            if daily_data and daily_data['transactions']:
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Daily Revenue", f"₹ {daily_data['total_revenue']:,.2f}")
                with col2:
                    st.metric("Total Weight", f"{daily_data['total_weight']:,.2f} kg")
                with col3:
                    st.metric("Transactions", daily_data['transaction_count'])
                
                st.markdown("---")
                st.subheader("Transactions on " + str(selected_date))
                df_daily = pd.DataFrame([
                    {
                        'Bill No': t['bill_no'],
                        'Customer': t['customer'],
                        'Weight (kg)': t['weight'],
                        'Rate (₹/kg)': t['rate'],
                        'Total (₹)': t['total_amount']
                    }
                    for t in daily_data['transactions']
                ])
                st.dataframe(df_daily, use_container_width=True, hide_index=True)
            else:
                st.info(f"📌 No transactions on {selected_date}")
        
        # Tab 2: Monthly Report
        with tab2:
            st.subheader("📊 Monthly Report")
            col1, col2 = st.columns(2)
            
            with col1:
                month = st.selectbox("Month", range(1, 13), format_func=lambda x: datetime(2024, x, 1).strftime("%B"))
            
            with col2:
                year = st.number_input("Year", min_value=2020, max_value=2100, value=date.today().year)
            
            try:
                from api.dashboard import get_monthly_revenue
                # This would require API endpoint
                st.info("Monthly report will show detailed breakdown by day and summary statistics")
            except:
                st.info("Monthly report feature coming soon")
        
        # Tab 3: Top Customers
        with tab3:
            st.subheader("⭐ Top Customers Report")
            days = st.slider("Last N Days", 1, 365, 30)
            
            top_customers = get_top_customers(days)
            if top_customers:
                df_top = pd.DataFrame([
                    {
                        'Rank': i+1,
                        'Customer': c['customer_name'],
                        'Transactions': c['transaction_count'],
                        'Total Weight (kg)': f"{c['total_weight']:.2f}",
                        'Total Revenue (₹)': f"{c['total_revenue']:.2f}",
                        'Avg Transaction (₹)': f"{c['average_transaction']:.2f}"
                    }
                    for i, c in enumerate(top_customers)
                ])
                st.dataframe(df_top, use_container_width=True, hide_index=True)
            else:
                st.info("📌 No customer data available")


if __name__ == "__main__":
    main()
