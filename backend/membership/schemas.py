from datetime import date
from pydantic import BaseModel

class MembershipCreate(BaseModel):
    student_id: int
    plan_name: str
    monthly_amount: float
    start_date: date
    payment_method: str = "cash"  # "cash" or "mindbody"
    paid: bool = False  # did they pay the first month today?