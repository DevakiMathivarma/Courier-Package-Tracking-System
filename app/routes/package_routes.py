from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session

from app.db import get_db

from app.models import Package, Customer, User

from app.schema.schema import (
    PackageCreate,
    PackageUpdate,
    PackageResponse,
    MessageResponse
)

from app.auth import (
    admin_required,
    get_current_user
)


router = APIRouter(
    tags=["Packages"]
)


# create package

@router.post(
    "/packages",
    response_model=PackageResponse
)
def create_package(
    package: PackageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    customer = db.query(Customer).filter(
        Customer.id == package.customer_id,
        Customer.is_deleted == 0
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    if current_user.role.lower() == "customer":

        if customer.user_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="You can create packages only for yourself"
            )

    new_package = Package(
        package_name=package.package_name,
        weight=package.weight,
        package_type=package.package_type,
        customer_id=package.customer_id
    )

    db.add(new_package)

    db.commit()

    db.refresh(new_package)

    return new_package

# view all packages

@router.get("/packages",response_model=list[PackageResponse])
def get_packages(skip: int = 0,limit: int = 10, db: Session = Depends(get_db),current_admin: User = Depends(admin_required)):

    packages = (
        db.query(Package)
        .filter(Package.is_deleted == 0)
        .offset(skip)
        .limit(limit)
        .all()
    )

    return packages


# view package by id

@router.get(
    "/packages/{package_id}",
    response_model=PackageResponse
)
def get_package(
    package_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    package = db.query(Package).filter(
        Package.id == package_id,
        Package.is_deleted == 0
    ).first()

    if not package:
        raise HTTPException(
            status_code=404,
            detail="Package not found"
        )

    if current_user.role.lower() == "customer":

        customer = db.query(Customer).filter(
            Customer.id == package.customer_id
        ).first()

        if customer.user_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="Access denied"
            )

    return package


# view my packages

@router.get(
    "/my-packages",
    response_model=list[PackageResponse]
)
def get_my_packages(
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

    packages = db.query(Package).filter(
        Package.customer_id == customer.id,
        Package.is_deleted == 0
    ).all()

    return packages


# update package

@router.put(
    "/packages/{package_id}",
    response_model=PackageResponse
)
def update_package(
    package_id: int,
    package_data: PackageUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    package = db.query(Package).filter(
        Package.id == package_id,
        Package.is_deleted == 0
    ).first()

    if not package:
        raise HTTPException(
            status_code=404,
            detail="Package not found"
        )

    if current_user.role.lower() == "customer":

        customer = db.query(Customer).filter(
            Customer.id == package.customer_id
        ).first()

        if customer.user_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="Access denied"
            )

    if package_data.package_name is not None:
        package.package_name = package_data.package_name

    if package_data.weight is not None:
        package.weight = package_data.weight

    if package_data.package_type is not None:
        package.package_type = package_data.package_type

    db.commit()

    db.refresh(package)

    return package


# soft delete package

@router.delete(
    "/packages/{package_id}",
    response_model=MessageResponse
)
def delete_package(
    package_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    package = db.query(Package).filter(
        Package.id == package_id,
        Package.is_deleted == 0
    ).first()

    if not package:
        raise HTTPException(
            status_code=404,
            detail="Package not found"
        )

    if current_user.role.lower() == "customer":

        customer = db.query(Customer).filter(
            Customer.id == package.customer_id
        ).first()

        if customer.user_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="Access denied"
            )

    package.is_deleted = 1

    db.commit()

    return {
        "message": "Package deleted successfully"
    }