from datetime import datetime
from sqlalchemy import Integer, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, relationship
from sqlalchemy.sql.functions import func
from app.models import db

class Category(db.Model):
    __tablename__ = "categories"

    id: Mapped[int] = db.mapped_column(Integer, primary_key=True)
    name: Mapped[str] = db.mapped_column(String(128), nullable=False, unique=True)

    products: Mapped[list["Product"]] = relationship(
        "Product",
        back_populates="category",
        lazy="select"
    )


class Product(db.Model):
    __tablename__ = "products"

    id: Mapped[int] = db.mapped_column(Integer, primary_key=True)
    name: Mapped[str] = db.mapped_column(String(100), nullable=False)
    price: Mapped[float] = db.mapped_column(Float, nullable=False)
    active: Mapped[bool] = db.mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = db.mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    # Додаємо user_id
    user_id: Mapped[int | None] = db.mapped_column(Integer, nullable=True)

    category_id: Mapped[int | None] = db.mapped_column(ForeignKey('categories.id'))
    category: Mapped["Category"] = relationship("Category", back_populates="products")

    def __repr__(self) -> str:
        return f"<Product {self.name} - ${self.price}>"
