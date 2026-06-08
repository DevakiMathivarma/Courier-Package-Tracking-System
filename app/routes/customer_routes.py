from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session

from app.db import get_db

from app.models import Customer, User

from app.schema.schema import (
    CustomerCreate,
    CustomerUpdate,
    CustomerResponse,
    MessageResponse
)

from app.auth import (
    admin_required,
    get_current_user
)

router = APIRouter(
    tags=["Customers"]
)


# create customer

@router.post(
    "/customers",
    response_model=CustomerResponse
)
def create_customer(
    customer: CustomerCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(admin_required)
):

    user = db.query(User).filter(
        User.id == customer.user_id
    ).first()

    if not user:

        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    existing_customer = db.query(Customer).filter(
        Customer.user_id == customer.user_id
    ).first()

    if existing_customer:

        raise HTTPException(
            status_code=400,
            detail="Customer profile already exists"
        )

    existing_email = db.query(Customer).filter(
        Customer.email == customer.email
    ).first()

    if existing_email:

        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    new_customer = Customer(
        name=customer.name,
        email=customer.email,
        phone=customer.phone,
        address=customer.address,
        user_id=customer.user_id
    )

    db.add(new_customer)

    db.commit()

    db.refresh(new_customer)

    return new_customer


# view all customers

@router.get("/customers",response_model=list[CustomerResponse])
def get_customers(skip: int = 0,limit: int = 10,db: Session = Depends(get_db),current_admin: User = Depends(admin_required)):

    customers = (
        db.query(Customer)
        .filter(Customer.is_deleted == 0)
        .offset(skip)
        .limit(limit)
        .all()
    )

    return customers


# view customer by id

@router.get(
    "/customers/{customer_id}",
    response_model=CustomerResponse
)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(admin_required)
):

    customer = db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.is_deleted == 0
    ).first()

    if not customer:

        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return customer


# customer view own profile

@router.get(
    "/my-profile",
    response_model=CustomerResponse
)
def my_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    customer = db.query(Customer).filter(
        Customer.user_id == current_user.id,
        Customer.is_deleted == 0
    ).first()

    if not customer:

        raise HTTPException(
            status_code=404,
            detail="Customer profile not found"
        )

    return customer


# update customer

@router.put(
    "/customers/{customer_id}",
    response_model=CustomerResponse
)
def update_customer(
    customer_id: int,
    customer_data: CustomerUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(admin_required)
):

    customer = db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.is_deleted == 0
    ).first()

    if not customer:

        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    if customer_data.name is not None:
        customer.name = customer_data.name

    if customer_data.email is not None:

        existing_email = db.query(Customer).filter(
            Customer.email == customer_data.email,
            Customer.id != customer_id
        ).first()

        if existing_email:

            raise HTTPException(
                status_code=400,
                detail="Email already exists"
            )

        customer.email = customer_data.email

    if customer_data.phone is not None:
        customer.phone = customer_data.phone

    if customer_data.address is not None:
        customer.address = customer_data.address

    db.commit()

    db.refresh(customer)

    return customer


# soft delete customer

@router.delete(
    "/customers/{customer_id}",
    response_model=MessageResponse
)
def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(admin_required)
):

    customer = db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.is_deleted == 0
    ).first()

    if not customer:

        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    customer.is_deleted = 1

    db.commit()

    return {
        "message": "Customer deleted successfully"
    }