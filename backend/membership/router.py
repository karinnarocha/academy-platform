import calendar
from datetime import date
from fastapi import APIRouter, HTTPException
from sqlmodel import select
from database import SessionDep
from membership.membership_model import Membership
from membership.schemas import MembershipCreate
from students.student_model import Student
from students.parent_model import Parent

router = APIRouter(prefix="/memberships", tags=["memberships"])

PAYMENT_METHODS = ["cash", "mindbody"]


def one_month_after(d: date, billing_day: int) -> date:
    # Same day next month. If that month is shorter (e.g. the 31st), use its last day.
    year = d.year + (d.month // 12)
    month = d.month % 12 + 1
    day = min(billing_day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


@router.post("/")
def create_membership(data: MembershipCreate, session: SessionDep) -> Membership:
    student = session.get(Student, data.student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    if not data.plan_name.strip():
        raise HTTPException(status_code=400, detail="Choose a plan.")
    if data.payment_method not in PAYMENT_METHODS:
        raise HTTPException(status_code=400, detail="Payment method must be cash or mindbody.")

    # One person = one membership (no duplicates)
    existing = session.exec(
        select(Membership).where(
            Membership.student_id == data.student_id,
            Membership.status != "cancelled",
        )
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"{student.first_name} already has a membership.")

    billing_day = data.start_date.day
    membership = Membership(
        student_id=data.student_id,
        plan_name=data.plan_name.strip(),
        monthly_amount=data.monthly_amount,
        start_date=data.start_date,
        billing_day=billing_day,
        payment_method=data.payment_method,
        # Paid today → next payment in a month. Not paid → due right away.
        next_due=one_month_after(data.start_date, billing_day) if data.paid else data.start_date,
    )
    session.add(membership)
    session.commit()
    session.refresh(membership)
    return membership


@router.get("/")
def list_memberships(session: SessionDep):
    # Each membership + the student's name + the contact's phone
    rows = session.exec(
        select(Membership, Student, Parent)
        .join(Student, Membership.student_id == Student.id)
        .join(Parent, Student.parent_id == Parent.id, isouter=True)
        .order_by(Membership.next_due)
    ).all()

    today = date.today()
    return [
        {
            "id": membership.id,
            "student_id": student.id,
            "student_name": f"{student.first_name} {student.last_name}",
            "phone": parent.phone if parent else "",
            "plan_name": membership.plan_name,
            "monthly_amount": membership.monthly_amount,
            "start_date": membership.start_date,
            "next_due": membership.next_due,
            "payment_method": membership.payment_method,
            "status": membership.status,
            "is_due": membership.next_due is not None and membership.next_due <= today,
        }
        for membership, student, parent in rows
    ]


@router.post("/{membership_id}/mark-paid")
def mark_paid(membership_id: int, session: SessionDep) -> Membership:
    membership = session.get(Membership, membership_id)
    if not membership:
        raise HTTPException(status_code=404, detail="Membership not found")
    # Push the due date one month forward
    membership.next_due = one_month_after(membership.next_due or membership.start_date, membership.billing_day)
    session.add(membership)
    session.commit()
    session.refresh(membership)
    return membership


@router.get("/{membership_id}")
def get_membership(membership_id: int, session: SessionDep) -> Membership:
    membership = session.get(Membership, membership_id)
    if not membership:
        raise HTTPException(status_code=404, detail="Membership not found")
    return membership


@router.put("/{membership_id}")
def update_membership(membership_id: int, updated_data: Membership, session: SessionDep) -> Membership:
    membership = session.get(Membership, membership_id)
    if not membership:
        raise HTTPException(status_code=404, detail="Membership not found")
    data = updated_data.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(membership, key, value)
    session.add(membership)
    session.commit()
    session.refresh(membership)
    return membership


@router.delete("/{membership_id}")
def delete_membership(membership_id: int, session: SessionDep):
    membership = session.get(Membership, membership_id)
    if not membership:
        raise HTTPException(status_code=404, detail="Membership not found")
    session.delete(membership)
    session.commit()
    return {"message": "Membership deleted successfully"}