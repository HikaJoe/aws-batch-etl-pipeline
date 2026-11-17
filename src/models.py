
from sqlalchemy import (
    BigInteger,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import declarative_base, relationship


Base = declarative_base()


class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(BigInteger, primary_key=True)
    customer_name = Column(String(150), nullable=False)
    email = Column(String(255))
    city = Column(String(100))
    country = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    sales = relationship("Sale", back_populates="customer")

    def __repr__(self):
        return (
            f"Customer(customer_id={self.customer_id}, "
            f"customer_name='{self.customer_name}')"
        )


class Product(Base):
    __tablename__ = "products"

    product_id = Column(BigInteger, primary_key=True)
    product_name = Column(String(150), nullable=False)
    category = Column(String(100))
    unit_price = Column(Numeric(12, 2), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    sales = relationship("Sale", back_populates="product")

    def __repr__(self):
        return (
            f"Product(product_id={self.product_id}, "
            f"product_name='{self.product_name}')"
        )


class Sale(Base):
    __tablename__ = "sales"

    sale_id = Column(BigInteger, primary_key=True)
    customer_id = Column(
        BigInteger,
        ForeignKey("customers.customer_id"),
    )
    product_id = Column(
        BigInteger,
        ForeignKey("products.product_id"),
    )
    quantity = Column(Integer, nullable=False)
    total_amount = Column(Numeric(12, 2), nullable=False)
    sale_date = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    customer = relationship("Customer", back_populates="sales")
    product = relationship("Product", back_populates="sales")

    def __repr__(self):
        return f"Sale(sale_id={self.sale_id}, total_amount={self.total_amount})"
