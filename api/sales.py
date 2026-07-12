"""
Sales Management Endpoints
Handles CRUD operations for sales transactions
Automatically calculates total_amount = weight * rate
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_, func
from typing import List, Optional
from datetime import datetime, date, timedelta

from api.database import get_db
from api.models import Sale, Customer
from api.schemas import SaleResponse, SaleCreate, SaleUpdate, SaleSimpleResponse

# Create router for sales endpoints
router = APIRouter(prefix="/sales", tags=["Sales"])


@router.post("", response_model=SaleResponse, status_code=status.HTTP_201_CREATED)
def create_sale(sale: SaleCreate, db: Session = Depends(get_db)):
    """
    Create a new sales transaction
    Automatically calculates: total_amount = weight × rate
    """
    try:
        customer = db.query(Customer).filter(Customer.id == sale.customer_id).first()
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Customer with ID {sale.customer_id} not found"
            )

        existing_bill = db.query(Sale).filter(Sale.bill_no == sale.bill_no).first()
        if existing_bill:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Bill number '{sale.bill_no}' already exists"
            )

        total_amount = round(sale.weight * sale.rate, 2)
        paid_amount = float(sale.paid_amount or 0.0)
        if paid_amount > total_amount:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Paid amount cannot exceed total sale amount"
            )

        sale_date = sale.sale_date if sale.sale_date else datetime.utcnow().date()

        db_sale = Sale(
            bill_no=sale.bill_no.strip(),
            customer_id=sale.customer_id,
            weight=sale.weight,
            rate=sale.rate,
            total_amount=total_amount,
            paid_amount=paid_amount,
            due_amount=round(total_amount - paid_amount, 2),
            sale_date=sale_date
        )

        db.add(db_sale)
        db.commit()
        db.refresh(db_sale)

        return db_sale

    except HTTPException:
        raise
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bill number already exists or invalid data"
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating sale: {str(e)}"
        )


@router.get("", response_model=List[SaleResponse])
def get_sales(
    customer_id: Optional[int] = Query(None, gt=0),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    Get all sales transactions with optional filters
    """
    try:
        query = db.query(Sale)

        if customer_id:
            query = query.filter(Sale.customer_id == customer_id)
        if start_date:
            query = query.filter(Sale.sale_date >= start_date)
        if end_date:
            query = query.filter(Sale.sale_date <= end_date)

        sales = query.order_by(Sale.sale_date.desc()).offset(skip).limit(limit).all()
        return sales

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching sales: {str(e)}"
        )


@router.get("/today/", response_model=List[SaleSimpleResponse])
def get_today_sales(db: Session = Depends(get_db)):
    """
    Get all sales for today
    """
    try:
        today = datetime.utcnow().date()
        sales = db.query(Sale).filter(Sale.sale_date == today).order_by(Sale.created_at.desc()).all()
        return sales
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching today's sales: {str(e)}"
        )


@router.get("/{sale_id}", response_model=SaleResponse)
def get_sale(sale_id: int, db: Session = Depends(get_db)):
    """
    Get a specific sale by ID
    """
    try:
        sale = db.query(Sale).filter(Sale.id == sale_id).first()
        if not sale:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Sale with ID {sale_id} not found"
            )
        return sale

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching sale: {str(e)}"
        )


@router.put("/{sale_id}", response_model=SaleResponse)
def update_sale(
    sale_id: int,
    sale_update: SaleUpdate,
    db: Session = Depends(get_db)
):
    """
    Update a sales transaction
    """
    try:
        db_sale = db.query(Sale).filter(Sale.id == sale_id).first()
        if not db_sale:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Sale with ID {sale_id} not found"
            )

        if sale_update.customer_id is not None:
            customer = db.query(Customer).filter(Customer.id == sale_update.customer_id).first()
            if not customer:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Customer with ID {sale_update.customer_id} not found"
                )
            db_sale.customer_id = sale_update.customer_id

        if sale_update.bill_no is not None:
            existing_bill = db.query(Sale).filter(
                and_(Sale.bill_no == sale_update.bill_no, Sale.id != sale_id)
            ).first()
            if existing_bill:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Bill number '{sale_update.bill_no}' already exists"
                )
            db_sale.bill_no = sale_update.bill_no.strip()

        if sale_update.weight is not None:
            db_sale.weight = sale_update.weight
        if sale_update.rate is not None:
            db_sale.rate = sale_update.rate
        if sale_update.sale_date is not None:
            db_sale.sale_date = sale_update.sale_date
        if sale_update.paid_amount is not None:
            if sale_update.paid_amount > db_sale.total_amount:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Paid amount cannot exceed total sale amount"
                )
            db_sale.paid_amount = sale_update.paid_amount

        if sale_update.weight is not None or sale_update.rate is not None:
            db_sale.total_amount = round(db_sale.weight * db_sale.rate, 2)

        db_sale.due_amount = round(max(db_sale.total_amount - db_sale.paid_amount, 0.0), 2)

        db.commit()
        db.refresh(db_sale)
        return db_sale

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating sale: {str(e)}"
        )


@router.delete("/{sale_id}", status_code=status.HTTP_200_OK)
def delete_sale(sale_id: int, db: Session = Depends(get_db)):
    """
    Delete a sales transaction
    """
    try:
        db_sale = db.query(Sale).filter(Sale.id == sale_id).first()
        if not db_sale:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Sale with ID {sale_id} not found"
            )

        bill_no = db_sale.bill_no
        db.delete(db_sale)
        db.commit()

        return {
            "message": f"Sale '{bill_no}' deleted successfully",
            "sale_id": sale_id
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting sale: {str(e)}"
        )
