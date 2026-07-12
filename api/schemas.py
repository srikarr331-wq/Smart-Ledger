"""
Pydantic Schemas
Data validation schemas for API requests and responses
"""

from pydantic import BaseModel, Field, validator
from datetime import datetime, date
from typing import Optional, List


# ============ CUSTOMER SCHEMAS ============

class CustomerBase(BaseModel):
    """Base customer schema"""
    name: str = Field(..., min_length=1, max_length=255, description="Customer name")
    phone: Optional[str] = Field(None, max_length=15, description="Phone number")

    @validator("name")
    def name_must_not_be_empty(cls, value: str):
        if not value.strip():
            raise ValueError("Customer name must not be empty")
        return value.strip()


class CustomerCreate(CustomerBase):
    """Schema for creating a new customer"""
    pass


class CustomerUpdate(BaseModel):
    """Schema for updating customer"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    phone: Optional[str] = Field(None, max_length=15)

    @validator("name")
    def name_cannot_be_blank(cls, value: Optional[str]):
        if value is not None and not value.strip():
            raise ValueError("Customer name must not be empty")
        return value.strip() if value is not None else value


class CustomerResponse(CustomerBase):
    """Schema for customer response"""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class CustomerDueResponse(BaseModel):
    """Schema for customer dues summary"""
    customer_id: int
    customer_name: str
    total_sales: float
    total_paid: float
    total_due: float
    overdue: bool

    class Config:
        from_attributes = True


# ============ SALE SCHEMAS ============

class SaleBase(BaseModel):
    """Base sale schema"""
    bill_no: str = Field(..., min_length=1, max_length=50, description="Bill number")
    customer_id: int = Field(..., gt=0, description="Customer ID")
    weight: float = Field(..., gt=0, description="Weight in kg")
    rate: float = Field(..., gt=0, description="Rate in ₹ per kg")
    paid_amount: Optional[float] = Field(0.0, ge=0, description="Amount paid at the time of sale")
    sale_date: Optional[date] = None

    @validator("bill_no")
    def bill_no_must_not_be_empty(cls, value: str):
        if not value.strip():
            raise ValueError("Bill number must not be empty")
        return value.strip()


class SaleCreate(SaleBase):
    """Schema for creating a new sale"""

    @validator("paid_amount")
    def validate_paid_amount(cls, value: Optional[float]):
        if value is None:
            return 0.0
        if value < 0:
            raise ValueError("Paid amount cannot be negative")
        return value


class SaleUpdate(BaseModel):
    """Schema for updating sale"""
    bill_no: Optional[str] = Field(None, min_length=1, max_length=50)
    customer_id: Optional[int] = Field(None, gt=0)
    weight: Optional[float] = Field(None, gt=0)
    rate: Optional[float] = Field(None, gt=0)
    paid_amount: Optional[float] = Field(None, ge=0)
    sale_date: Optional[date] = None

    @validator("paid_amount")
    def validate_paid_amount(cls, value: Optional[float]):
        if value is not None and value < 0:
            raise ValueError("Paid amount cannot be negative")
        return value


class SaleResponse(SaleBase):
    """Schema for sale response"""
    id: int
    total_amount: float
    due_amount: float
    created_at: datetime
    customer: CustomerResponse

    class Config:
        from_attributes = True


class SaleSimpleResponse(BaseModel):
    """Simplified sale response without nested customer"""
    id: int
    bill_no: str
    customer_id: int
    weight: float
    rate: float
    total_amount: float
    paid_amount: float
    due_amount: float
    sale_date: date

    class Config:
        from_attributes = True


# ============ PAYMENT SCHEMAS ============

class PaymentBase(BaseModel):
    """Base payment schema"""
    customer_id: int = Field(..., gt=0, description="Customer ID")
    sale_id: int = Field(..., ge=0, description="Sale ID (0 for bulk/total customer payment)")
    amount_paid: float = Field(..., gt=0, description="Payment amount")
    payment_date: Optional[date] = None
    notes: Optional[str] = Field(None, max_length=255)


class PaymentCreate(PaymentBase):
    """Schema for creating a payment"""
    pass


class PaymentResponse(PaymentBase):
    """Schema for payment response"""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ============ DASHBOARD SCHEMAS ============

class DashboardMetrics(BaseModel):
    """Schema for dashboard metrics"""
    today_revenue: float = Field(description="Today's total revenue in ₹")
    total_revenue: float = Field(description="Total revenue in ₹")
    total_weight_sold: float = Field(description="Total weight sold in kg")
    total_customers: int = Field(description="Total number of customers")
    today_transactions: int = Field(description="Number of transactions today")
    total_transactions: int = Field(description="Total transactions")
    total_outstanding_due: float = Field(description="Total outstanding due amount")
    total_due_customers: int = Field(description="Number of customers with outstanding dues")
    today_collections: float = Field(description="Total collections received today")


class RecentTransactionResponse(BaseModel):
    """Schema for recent transactions"""
    id: int
    bill_no: str
    customer_name: str
    weight: float
    rate: float
    total_amount: float
    due_amount: float
    sale_date: date


# ============ ERROR SCHEMAS ============

class ErrorResponse(BaseModel):
    """Standard error response"""
    detail: str
    status_code: int = Field(description="HTTP status code")
