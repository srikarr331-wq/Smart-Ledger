"""
SQLAlchemy Database Models
Defines the structure of tables in SQLite
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Date
from sqlalchemy.orm import relationship
from datetime import datetime
from api.database import Base


class Customer(Base):
    """
    Customer Model
    Stores customer information for the poultry business
    """
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    phone = Column(String(15), unique=True, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    sales = relationship("Sale", back_populates="customer", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="customer", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Customer(id={self.id}, name='{self.name}', phone='{self.phone}')>"


class Sale(Base):
    """
    Sale Model
    Stores all sales transactions
    Formula: total_amount = weight * rate
    """
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    bill_no = Column(String(50), unique=True, nullable=False, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False, index=True)
    weight = Column(Float, nullable=False)  # in kg
    rate = Column(Float, nullable=False)    # in ₹ per kg
    total_amount = Column(Float, nullable=False)  # weight * rate
    paid_amount = Column(Float, default=0.0, nullable=False)
    due_amount = Column(Float, default=0.0, nullable=False)
    sale_date = Column(Date, default=datetime.utcnow().date, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    customer = relationship("Customer", back_populates="sales")
    payments = relationship("Payment", back_populates="sale", cascade="all, delete-orphan")

    def __repr__(self):
        return (
            f"<Sale(id={self.id}, bill_no='{self.bill_no}', total=₹{self.total_amount}, "
            f"paid=₹{self.paid_amount}, due=₹{self.due_amount})>"
        )


class Payment(Base):
    """
    Payment Model
    Stores payment records for customer sales
    """
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False, index=True)
    sale_id = Column(Integer, ForeignKey("sales.id"), nullable=False, index=True)
    amount_paid = Column(Float, nullable=False)
    payment_date = Column(Date, default=datetime.utcnow().date, nullable=False, index=True)
    notes = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    customer = relationship("Customer", back_populates="payments")
    sale = relationship("Sale", back_populates="payments")

    def __repr__(self):
        return (
            f"<Payment(id={self.id}, sale_id={self.sale_id}, customer_id={self.customer_id}, "
            f"amount_paid=₹{self.amount_paid})>"
        )
