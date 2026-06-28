from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Enum, Date
from sqlalchemy.orm import relationship
from datetime import datetime, date
import enum
from database import Base

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    EMPLOYEE = "employee"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    password_hash = Column(String(255))
    role = Column(Enum(UserRole), default=UserRole.EMPLOYEE)
    full_name = Column(String(100))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    
    operations = relationship("Operation", back_populates="user")
    salaries = relationship("Salary", back_populates="user")

class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True)
    description = Column(String(255))
    sku = Column(String(50), unique=True, index=True)
    price = Column(Float, default=0.0)
    min_stock = Column(Integer, default=0)
    current_stock = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    operations = relationship("Operation", back_populates="product")
    loadings = relationship("Loading", back_populates="product")

class Operation(Base):
    __tablename__ = "operations"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    type = Column(String(20))  # income, outcome
    quantity = Column(Integer)
    note = Column(String(255))
    created_at = Column(DateTime, default=datetime.now)
    
    product = relationship("Product", back_populates="operations")
    user = relationship("User", back_populates="operations")

class Car(Base):
    __tablename__ = "cars"
    
    id = Column(Integer, primary_key=True, index=True)
    number = Column(String(20), unique=True, index=True)
    driver_name = Column(String(100))
    capacity = Column(Integer)
    is_available = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)

class Loading(Base):
    __tablename__ = "loadings"
    
    id = Column(Integer, primary_key=True, index=True)
    car_id = Column(Integer, ForeignKey("cars.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    quantity = Column(Integer)
    loading_date = Column(DateTime, default=datetime.now)
    created_at = Column(DateTime, default=datetime.now)
    status = Column(String(20), default="pending")
    
    car = relationship("Car")
    product = relationship("Product", back_populates="loadings")
    user = relationship("User")

# ========== НОВЫЕ МОДЕЛИ ==========

class Salary(Base):
    """Зарплата сотрудников"""
    __tablename__ = "salaries"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    amount = Column(Float)
    month = Column(Integer)
    year = Column(Integer)
    paid_date = Column(DateTime, default=datetime.now)
    note = Column(String(255))
    status = Column(String(20), default="paid")
    
    user = relationship("User", back_populates="salaries")

class DailyRevenue(Base):
    """Дневная выручка"""
    __tablename__ = "daily_revenues"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, unique=True, index=True)
    total_income = Column(Float, default=0.0)
    total_outcome = Column(Float, default=0.0)
    profit = Column(Float, default=0.0)
    total_sales = Column(Integer, default=0)
    note = Column(String(255))
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)