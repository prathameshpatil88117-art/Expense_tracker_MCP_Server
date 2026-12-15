import datetime as dt

from sqlalchemy import Numeric
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Expense(Base):
    __tablename__ = "expenses"

    id: Mapped[int] = mapped_column(primary_key=True)
    date: Mapped[dt.date]
    amount: Mapped[float] = mapped_column(Numeric(12, 2, asdecimal=False))
    category: Mapped[str]
    subcategory: Mapped[str] = mapped_column(default="")
    note: Mapped[str] = mapped_column(default="")
