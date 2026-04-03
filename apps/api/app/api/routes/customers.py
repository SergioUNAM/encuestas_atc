from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.customer import Customer
from app.schemas.customer import CustomerCreate, CustomerRead
from app.services.customer import create_customer, list_customers

router = APIRouter(prefix="/customers", tags=["customers"])


@router.get("", response_model=list[CustomerRead])
def get_customers(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> list[Customer]:
    return list_customers(db)


@router.post("", response_model=CustomerRead)
def post_customer(
    payload: CustomerCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> Customer:
    return create_customer(db, payload)
