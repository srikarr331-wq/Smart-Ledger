"""
Payment Management Endpoints
Handles customer payment creation and payment history retrieval
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, date
from typing import List, Optional

from api.database import get_db
from api.models import Payment, Customer, Sale
from api.schemas import PaymentCreate, PaymentResponse

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
def create_payment(payment: PaymentCreate, db: Session = Depends(get_db)):
    """Create a new payment against an existing sale and customer"""
    try:
        customer = db.query(Customer).filter(Customer.id == payment.customer_id).first()
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Customer with ID {payment.customer_id} not found"
            )

        if payment.amount_paid <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Payment amount must be greater than zero"
            )

        # Handle bulk customer payment (sale_id = 0)
        if payment.sale_id == 0:
            # Get all customer's sales with outstanding dues, ordered by sale_date DESC (most recent first)
            customer_sales = db.query(Sale).filter(
                Sale.customer_id == payment.customer_id,
                Sale.due_amount > 0
            ).order_by(Sale.sale_date.desc()).all()

            if not customer_sales:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Customer has no outstanding dues"
                )

            # Calculate total due
            total_due = sum(sale.due_amount for sale in customer_sales)

            if payment.amount_paid > total_due:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Payment exceeds total outstanding due amount of ₹{total_due:.2f}"
                )

            # Distribute payment across sales (most recent first)
            amount_remaining = float(payment.amount_paid)
            last_payment = None

            for sale in customer_sales:
                if amount_remaining <= 0:
                    break

                # Apply payment to this sale
                payment_for_sale = min(amount_remaining, sale.due_amount)
                sale.paid_amount = float(sale.paid_amount + payment_for_sale)
                sale.due_amount = float(max(sale.total_amount - sale.paid_amount, 0.0))

                db_payment = Payment(
                    customer_id=payment.customer_id,
                    sale_id=sale.id,
                    amount_paid=payment_for_sale,
                    payment_date=payment.payment_date or date.today(),
                    notes=payment.notes.strip() if payment.notes else None
                )

                db.add(db_payment)
                last_payment = db_payment
                amount_remaining -= payment_for_sale

            db.commit()
            db.refresh(last_payment)
            return last_payment

        # Handle single sale payment (normal case)
        sale = db.query(Sale).filter(Sale.id == payment.sale_id, Sale.customer_id == payment.customer_id).first()
        if not sale:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Sale with ID {payment.sale_id} not found for the customer"
            )

        if payment.amount_paid > sale.due_amount:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Payment exceeds outstanding due amount of ₹{sale.due_amount:.2f}"
            )

        amount_paid = float(payment.amount_paid)
        sale.paid_amount = float(sale.paid_amount + amount_paid)
        sale.due_amount = float(max(sale.total_amount - sale.paid_amount, 0.0))

        db_payment = Payment(
            customer_id=payment.customer_id,
            sale_id=payment.sale_id,
            amount_paid=amount_paid,
            payment_date=payment.payment_date or date.today(),
            notes=payment.notes.strip() if payment.notes else None
        )

        db.add(db_payment)
        db.commit()
        db.refresh(db_payment)
        db.refresh(sale)

        return db_payment

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating payment: {str(e)}"
        )


@router.get("", response_model=List[PaymentResponse])
def get_payments(
    customer_id: Optional[int] = Query(None, gt=0),
    sale_id: Optional[int] = Query(None, gt=0),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Retrieve payment history with optional customer or sale filters"""
    try:
        query = db.query(Payment)
        if customer_id:
            query = query.filter(Payment.customer_id == customer_id)
        if sale_id:
            query = query.filter(Payment.sale_id == sale_id)

        payments = query.order_by(Payment.payment_date.desc()).offset(skip).limit(limit).all()
        return payments

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching payments: {str(e)}"
        )


@router.get("/{payment_id}", response_model=PaymentResponse)
def get_payment(payment_id: int, db: Session = Depends(get_db)):
    """Retrieve a specific payment by ID"""
    try:
        payment = db.query(Payment).filter(Payment.id == payment_id).first()
        if not payment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Payment with ID {payment_id} not found"
            )
        return payment
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching payment: {str(e)}"
        )
