from datetime import datetime, timezone
from app.models import db
from flask_login import UserMixin
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, DateTime


class User(db.Model, UserMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)

    image: Mapped[str] = mapped_column(
        String(100),
        nullable=True,
        default="profile_default.jpg"
    )

    about_me: Mapped[str | None] = mapped_column(String(140))
    last_seen: Mapped[datetime | None] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    posts: Mapped[list["Post"]] = relationship(
        "Post",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    def set_password(self, password):
        from app import bcrypt
        self.password = bcrypt.generate_password_hash(password).decode("utf-8")

    def check_password(self, password):
        from app import bcrypt
        return bcrypt.check_password_hash(self.password, password)
