import datetime as dt
import os

from fastmcp import FastMCP
from fastmcp.dependencies import Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Expense

Base.metadata.create_all(engine)  # creates the table if it is missing

mcp = FastMCP(name="Expense Tracker")


def find(db: Session, expense_id: int) -> Expense:
    expense = db.get(Expense, expense_id)
    if expense is None:
        raise ValueError("Expense not found")
    return expense


def to_dict(e: Expense) -> dict:
    return {"id": e.id, "date": e.date.isoformat(), "amount": e.amount,
            "category": e.category, "subcategory": e.subcategory, "note": e.note}


@mcp.tool()
def add_expense(date: dt.date, amount: float, category: str,
                subcategory: str = "", note: str = "",
                db: Session = Depends(get_db)):
    """Add a new expense. Date is YYYY-MM-DD."""
    expense = Expense(date=date, amount=amount, category=category,
                      subcategory=subcategory, note=note)
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return to_dict(expense)


@mcp.tool()
def list_expenses(start_date: dt.date, end_date: dt.date,
                  db: Session = Depends(get_db)):
    """List expenses between two dates."""
    query = (select(Expense)
             .where(Expense.date.between(start_date, end_date))
             .order_by(Expense.date))
    return [to_dict(e) for e in db.scalars(query)]


@mcp.tool()
def edit_expense(expense_id: int, date: dt.date, amount: float, category: str,
                 subcategory: str = "", note: str = "",
                 db: Session = Depends(get_db)):
    """Replace all details of an expense. Send every field, including unchanged ones."""
    expense = find(db, expense_id)
    expense.date = date
    expense.amount = amount
    expense.category = category
    expense.subcategory = subcategory
    expense.note = note
    db.commit()
    db.refresh(expense)
    return to_dict(expense)


@mcp.tool()
def delete_expense(expense_id: int, db: Session = Depends(get_db)):
    """Delete an expense by its id."""
    db.delete(find(db, expense_id))
    db.commit()
    return {"deleted": expense_id}


@mcp.tool()
def summarize(start_date: dt.date, end_date: dt.date,
              db: Session = Depends(get_db)):
    """Total spending per category between two dates."""
    query = (select(Expense.category, func.sum(Expense.amount))
             .where(Expense.date.between(start_date, end_date))
             .group_by(Expense.category))
    return [{"category": c, "total": total} for c, total in db.execute(query)]


@mcp.resource("expense://categories", mime_type="application/json")
def categories():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "categories.json")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


if __name__ == "__main__":
    mcp.run()
