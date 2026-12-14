from typing import Optional
from datetime import date
from sqlmodel import SQLModel, Field

class Membership(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    student_id: int = Field(foreign_key="student.id")  # links to the student from the trial form
    plan_name: str  # e.g. "Kids Monthly"
    monthly_amount: float
    start_date: date
    billing_day: int  # day of month payment is due (taken from start_date)
    next_due: Optional[date] = None  # when the next payment is due
    payment_method: str = "cash"  # "cash" (staff marks paid) or "mindbody" (synced later)
    stripe_customer_id: Optional[str] = None  # not used, Mindbody will handle cards
    status: str = "active"  # "active", "frozen", "cancelled"