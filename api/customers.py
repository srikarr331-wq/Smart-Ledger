"""
Customer Management Endpoints
Handles CRUD operations for customers
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import func
from datetime import datetime, timedelta
from typing import List, Optional

from api.database import get_db
from api.models import Customer, Sale
from api.schemas import CustomerResponse, CustomerCreate, CustomerUpdate, CustomerDueResponse

# Create router for customer endpoints
router = APIRouter(prefix="/customers", tags=["Customers"])


@router.post("", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
def create_customer(customer: CustomerCreate, db: Session = Depends(get_db)):
    """
    Create a new customer
    
    Request body:
    - name: Customer name (required)
    - phone: Phone number (optional)
    
    Returns: Created customer object
    """
    try:
        # Check if customer already exists
        existing_customer = db.query(Customer).filter(
            Customer.name == customer.name.strip()
        ).first()
        
        if existing_customer:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Customer '{customer.name}' already exists"
            )
        
        # Create new customer
        db_customer = Customer(
            name=customer.name.strip(),
            phone=customer.phone.strip() if customer.phone else None
        )
        db.add(db_customer)
        db.commit()
        db.refresh(db_customer)
        
        return db_customer
    
    except IntegrityError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Customer with this phone number already exists"
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating customer: {str(e)}"
        )


@router.get("", response_model=List[CustomerResponse])
def get_customers(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    Get all customers with pagination
    
    Query parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Number of records to return (default: 100, max: 1000)
    
    Returns: List of customers
    """
    try:
        customers = db.query(Customer).offset(skip).limit(limit).all()
        return customers
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching customers: {str(e)}"
        )


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    """
    Get a specific customer by ID
    
    Path parameters:
    - customer_id: Customer ID
    
    Returns: Customer object
    """
    try:
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Customer with ID {customer_id} not found"
            )
        
        return customer
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching customer: {str(e)}"
        )


@router.put("/{customer_id}", response_model=CustomerResponse)
def update_customer(
    customer_id: int,
    customer_update: CustomerUpdate,
    db: Session = Depends(get_db)
):
    """
    Update a customer
    
    Path parameters:
    - customer_id: Customer ID
    
    Request body:
    - name: New customer name (optional)
    - phone: New phone number (optional)
    
    Returns: Updated customer object
    """
    try:
        db_customer = db.query(Customer).filter(Customer.id == customer_id).first()
        
        if not db_customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Customer with ID {customer_id} not found"
            )
        
        # Update only provided fields
        if customer_update.name is not None:
            db_customer.name = customer_update.name.strip()
        
        if customer_update.phone is not None:
            db_customer.phone = customer_update.phone.strip() if customer_update.phone else None
        
        db.commit()
        db.refresh(db_customer)
        
        return db_customer
    
    except HTTPException:
        raise
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Customer with this phone number already exists"
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating customer: {str(e)}"
        )


@router.delete("/{customer_id}", status_code=status.HTTP_200_OK)
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    """
    Delete a customer and all associated sales
    
    Path parameters:
    - customer_id: Customer ID
    
    Returns: Success message
    """
    try:
        db_customer = db.query(Customer).filter(Customer.id == customer_id).first()
        
        if not db_customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Customer with ID {customer_id} not found"
            )
        
        # Delete associated sales (cascaded by model definition)
        db.delete(db_customer)
        db.commit()
        
        return {
            "message": f"Customer '{db_customer.name}' deleted successfully",
            "customer_id": customer_id
        }
    
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting customer: {str(e)}"
        )


@router.get("/{customer_id}/history", response_model=List[dict])
def get_customer_history(customer_id: int, db: Session = Depends(get_db)):
    """
    Get all sales history for a specific customer
    
    Path parameters:
    - customer_id: Customer ID
    
    Returns: List of transactions for the customer
    """
    try:
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Customer with ID {customer_id} not found"
            )
        
        sales = db.query(Sale).filter(Sale.customer_id == customer_id).all()
        
        return [
            {
                "id": sale.id,
                "bill_no": sale.bill_no,
                "weight": sale.weight,
                "rate": sale.rate,
                "total_amount": sale.total_amount,
                "sale_date": sale.sale_date
            }
            for sale in sales
        ]
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching customer history: {str(e)}"
        )


@router.get("/{customer_id}/dues", response_model=CustomerDueResponse)
def get_customer_dues(customer_id: int, db: Session = Depends(get_db)):
    """
    Get due summary for a specific customer
    """
    try:
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Customer with ID {customer_id} not found"
            )

        total_sales = db.query(func.sum(Sale.total_amount)).filter(Sale.customer_id == customer_id).scalar() or 0.0
        total_paid = db.query(func.sum(Sale.paid_amount)).filter(Sale.customer_id == customer_id).scalar() or 0.0
        total_due = max(float(total_sales - total_paid), 0.0)
        overdue = any(sale.due_amount > 0 and (sale.sale_date < datetime.utcnow().date() - timedelta(days=30)) for sale in customer.sales)

        return CustomerDueResponse(
            customer_id=customer.id,
            customer_name=customer.name,
            total_sales=round(float(total_sales), 2),
            total_paid=round(float(total_paid), 2),
            total_due=round(total_due, 2),
            overdue=overdue
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching customer dues: {str(e)}"
        )


@router.get("/dues", response_model=List[CustomerDueResponse])
def get_all_customer_dues(
    search: Optional[str] = Query(None, description="Search by customer name"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    Get due summaries for all customers
    """
    try:
        query = db.query(Customer)
        if search:
            query = query.filter(Customer.name.ilike(f"%{search}%"))

        customers = query.order_by(Customer.name).offset(skip).limit(limit).all()
        results = []
        for customer in customers:
            total_sales = db.query(func.sum(Sale.total_amount)).filter(Sale.customer_id == customer.id).scalar() or 0.0
            total_paid = db.query(func.sum(Sale.paid_amount)).filter(Sale.customer_id == customer.id).scalar() or 0.0
            total_due = max(float(total_sales - total_paid), 0.0)
            overdue = any(sale.due_amount > 0 and (sale.sale_date < datetime.utcnow().date() - timedelta(days=30)) for sale in customer.sales)

            results.append(CustomerDueResponse(
                customer_id=customer.id,
                customer_name=customer.name,
                total_sales=round(float(total_sales), 2),
                total_paid=round(float(total_paid), 2),
                total_due=round(total_due, 2),
                overdue=overdue
            ))

        return results

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching customer dues: {str(e)}"
        )
