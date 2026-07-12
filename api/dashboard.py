"""
Dashboard Analytics Endpoints
Provides business metrics and analytics
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, date, timedelta
from typing import List

from api.database import get_db
from api.models import Sale, Customer, Payment
from api.schemas import DashboardMetrics, RecentTransactionResponse

# Create router for dashboard endpoints
router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("", response_model=DashboardMetrics)
def get_dashboard_metrics(db: Session = Depends(get_db)):
    """
    Get main dashboard metrics
    """
    try:
        today = datetime.utcnow().date()

        today_sales = db.query(func.sum(Sale.total_amount)).filter(Sale.sale_date == today).scalar()
        today_revenue = float(today_sales) if today_sales else 0.0

        total_revenue_result = db.query(func.sum(Sale.total_amount)).scalar()
        total_revenue = float(total_revenue_result) if total_revenue_result else 0.0

        total_weight_result = db.query(func.sum(Sale.weight)).scalar()
        total_weight = float(total_weight_result) if total_weight_result else 0.0

        total_customers = db.query(func.count(Customer.id)).scalar()

        today_transactions = db.query(func.count(Sale.id)).filter(Sale.sale_date == today).scalar()
        total_transactions = db.query(func.count(Sale.id)).scalar()

        total_outstanding_due = db.query(func.sum(Sale.due_amount)).scalar() or 0.0

        due_customer_ids = db.query(Sale.customer_id).filter(Sale.due_amount > 0).distinct().all()
        total_due_customers = len(due_customer_ids)

        today_collections_sales = db.query(func.sum(Sale.paid_amount)).filter(Sale.sale_date == today).scalar() or 0.0
        today_collections_payments = db.query(func.sum(Payment.amount_paid)).filter(Payment.payment_date == today).scalar() or 0.0
        today_collections = float(today_collections_sales + today_collections_payments)

        return DashboardMetrics(
            today_revenue=round(today_revenue, 2),
            total_revenue=round(total_revenue, 2),
            total_weight_sold=round(total_weight, 2),
            total_customers=total_customers,
            today_transactions=today_transactions,
            total_transactions=total_transactions,
            total_outstanding_due=round(float(total_outstanding_due), 2),
            total_due_customers=total_due_customers,
            today_collections=round(today_collections, 2)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching dashboard metrics: {str(e)}"
        )


@router.get("/recent-transactions", response_model=List[RecentTransactionResponse])
def get_recent_transactions(
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Get recent sales transactions
    
    Query parameters:
    - limit: Number of recent transactions to return (default: 10, max: 100)
    
    Returns: List of recent transactions with customer names
    """
    try:
        sales = db.query(Sale).order_by(Sale.created_at.desc()).limit(limit).all()
        
        return [
            RecentTransactionResponse(
                id=sale.id,
                bill_no=sale.bill_no,
                customer_name=sale.customer.name,
                weight=sale.weight,
                rate=sale.rate,
                total_amount=sale.total_amount,
                sale_date=sale.sale_date
            )
            for sale in sales
        ]
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching recent transactions: {str(e)}"
        )


@router.get("/daily-revenue/{day_date}", response_model=dict)
def get_daily_revenue(day_date: date, db: Session = Depends(get_db)):
    """
    Get daily revenue and statistics for a specific date
    
    Path parameters:
    - day_date: Date in YYYY-MM-DD format
    
    Returns: Daily revenue metrics
    """
    try:
        daily_sales = db.query(Sale).filter(Sale.sale_date == day_date).all()
        
        total_revenue = sum(sale.total_amount for sale in daily_sales)
        total_weight = sum(sale.weight for sale in daily_sales)
        transaction_count = len(daily_sales)
        
        return {
            "date": day_date,
            "total_revenue": round(total_revenue, 2),
            "total_weight": round(total_weight, 2),
            "transaction_count": transaction_count,
            "average_transaction": round(total_revenue / transaction_count, 2) if transaction_count > 0 else 0,
            "transactions": [
                {
                    "bill_no": sale.bill_no,
                    "customer": sale.customer.name,
                    "weight": sale.weight,
                    "rate": sale.rate,
                    "total_amount": sale.total_amount
                }
                for sale in daily_sales
            ]
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching daily revenue: {str(e)}"
        )


@router.get("/monthly-revenue/{year}/{month}", response_model=dict)
def get_monthly_revenue(year: int, month: int, db: Session = Depends(get_db)):
    """
    Get monthly revenue and statistics
    
    Path parameters:
    - year: Year (YYYY)
    - month: Month (1-12)
    
    Returns: Monthly revenue metrics with daily breakdown
    """
    try:
        # Validate month
        if month < 1 or month > 12:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Month must be between 1 and 12"
            )
        
        # Get all sales for the month
        monthly_sales = db.query(Sale).filter(
            func.year(Sale.sale_date) == year,
            func.month(Sale.sale_date) == month
        ).all()
        
        total_revenue = sum(sale.total_amount for sale in monthly_sales)
        total_weight = sum(sale.weight for sale in monthly_sales)
        transaction_count = len(monthly_sales)
        
        # Group by date
        daily_breakdown = {}
        for sale in monthly_sales:
            date_key = str(sale.sale_date)
            if date_key not in daily_breakdown:
                daily_breakdown[date_key] = {
                    "revenue": 0,
                    "weight": 0,
                    "transactions": 0
                }
            daily_breakdown[date_key]["revenue"] += sale.total_amount
            daily_breakdown[date_key]["weight"] += sale.weight
            daily_breakdown[date_key]["transactions"] += 1
        
        # Sort by date
        sorted_daily = {
            k: {
                "revenue": round(v["revenue"], 2),
                "weight": round(v["weight"], 2),
                "transactions": v["transactions"]
            }
            for k, v in sorted(daily_breakdown.items())
        }
        
        return {
            "year": year,
            "month": month,
            "total_revenue": round(total_revenue, 2),
            "total_weight": round(total_weight, 2),
            "transaction_count": transaction_count,
            "average_daily_revenue": round(total_revenue / max(len(daily_breakdown), 1), 2),
            "daily_breakdown": sorted_daily
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching monthly revenue: {str(e)}"
        )


@router.get("/top-customers", response_model=List[dict])
def get_top_customers(
    limit: int = Query(10, ge=1, le=50),
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """
    Get top customers by revenue in the last N days
    
    Query parameters:
    - limit: Number of top customers to return (default: 10, max: 50)
    - days: Number of days to consider (default: 30, max: 365)
    
    Returns: Top customers with their purchase statistics
    """
    try:
        cutoff_date = datetime.utcnow().date() - timedelta(days=days)
        
        # Get sales from the last N days
        sales = db.query(Sale).filter(Sale.sale_date >= cutoff_date).all()
        
        # Group by customer
        customer_stats = {}
        for sale in sales:
            customer_id = sale.customer_id
            if customer_id not in customer_stats:
                customer_stats[customer_id] = {
                    "customer_name": sale.customer.name,
                    "customer_id": customer_id,
                    "total_revenue": 0,
                    "total_weight": 0,
                    "transaction_count": 0
                }
            
            customer_stats[customer_id]["total_revenue"] += sale.total_amount
            customer_stats[customer_id]["total_weight"] += sale.weight
            customer_stats[customer_id]["transaction_count"] += 1
        
        # Sort by revenue and format
        top_customers = sorted(
            [
                {
                    "customer_id": v["customer_id"],
                    "customer_name": v["customer_name"],
                    "total_revenue": round(v["total_revenue"], 2),
                    "total_weight": round(v["total_weight"], 2),
                    "transaction_count": v["transaction_count"],
                    "average_transaction": round(v["total_revenue"] / v["transaction_count"], 2)
                }
                for v in customer_stats.values()
            ],
            key=lambda x: x["total_revenue"],
            reverse=True
        )[:limit]
        
        return top_customers
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching top customers: {str(e)}"
        )


@router.get("/top-dues", response_model=List[dict])
def get_top_due_customers(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """
    Get top customers by total outstanding dues
    """
    try:
        due_summary = db.query(
            Sale.customer_id,
            func.sum(Sale.total_amount).label("total_sales"),
            func.sum(Sale.paid_amount).label("total_paid"),
            func.sum(Sale.due_amount).label("total_due")
        ).filter(Sale.due_amount > 0).group_by(Sale.customer_id).all()

        customers = []
        for customer_id, total_sales, total_paid, total_due in due_summary:
            customer = db.query(Customer).filter(Customer.id == customer_id).first()
            if not customer:
                continue

            customers.append(
                {
                    "customer_id": customer_id,
                    "customer_name": customer.name,
                    "total_sales": round(float(total_sales), 2),
                    "total_paid": round(float(total_paid), 2),
                    "total_due": round(float(total_due), 2),
                }
            )

        customers.sort(key=lambda x: x["total_due"], reverse=True)
        return customers[:limit]

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching top due customers: {str(e)}"
        )


@router.get("/weekly-summary", response_model=dict)
def get_weekly_summary(db: Session = Depends(get_db)):
    """
    Get summary statistics for the current week (Monday to Sunday)
    
    Returns: Weekly revenue, weight, and transaction summary
    """
    try:
        today = datetime.utcnow().date()
        # Get Monday of this week
        monday = today - timedelta(days=today.weekday())
        sunday = monday + timedelta(days=6)
        
        weekly_sales = db.query(Sale).filter(
            Sale.sale_date >= monday,
            Sale.sale_date <= sunday
        ).all()
        
        total_revenue = sum(sale.total_amount for sale in weekly_sales)
        total_weight = sum(sale.weight for sale in weekly_sales)
        transaction_count = len(weekly_sales)
        
        # Group by day of week
        daily_data = {}
        days_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        
        for i in range(7):
            day_date = monday + timedelta(days=i)
            daily_data[days_names[i]] = {
                "date": str(day_date),
                "revenue": 0,
                "weight": 0,
                "transactions": 0
            }
        
        for sale in weekly_sales:
            day_index = sale.sale_date.weekday()
            day_name = days_names[day_index]
            daily_data[day_name]["revenue"] += sale.total_amount
            daily_data[day_name]["weight"] += sale.weight
            daily_data[day_name]["transactions"] += 1
        
        # Round values
        for day in daily_data.values():
            day["revenue"] = round(day["revenue"], 2)
            day["weight"] = round(day["weight"], 2)
        
        return {
            "week_start": str(monday),
            "week_end": str(sunday),
            "total_revenue": round(total_revenue, 2),
            "total_weight": round(total_weight, 2),
            "transaction_count": transaction_count,
            "daily_breakdown": daily_data
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching weekly summary: {str(e)}"
        )
