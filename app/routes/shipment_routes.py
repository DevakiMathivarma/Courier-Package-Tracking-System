from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session

from app.db import get_db

from app.models import (
    Shipment,
    Package,
    User,
    Customer,
    ShipmentStatus
)

from app.schema.schema import (
    ShipmentCreate,
    ShipmentUpdate,
    ShipmentResponse,
    MessageResponse
)

from app.auth import (
    admin_required,
    get_current_user
)


router = APIRouter(
    tags=["Shipments"]
)


# create shipment

@router.post(
    "/shipments",
    response_model=ShipmentResponse
)
def create_shipment(
    shipment: ShipmentCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(admin_required)
):

    package = db.query(Package).filter(
        Package.id == shipment.package_id,
        Package.is_deleted == 0
    ).first()

    if not package:
        raise HTTPException(
            status_code=404,
            detail="Package not found"
        )

    existing_shipment = db.query(Shipment).filter(
        Shipment.package_id == shipment.package_id
    ).first()

    if existing_shipment:
        raise HTTPException(
            status_code=400,
            detail="Shipment already exists for this package"
        )

    new_shipment = Shipment(
        package_id=shipment.package_id
    )

    db.add(new_shipment)

    db.commit()

    db.refresh(new_shipment)

    return new_shipment

# view all shipments

@router.get( "/shipments",response_model=list[ShipmentResponse])
def get_shipments( skip: int = 0, limit: int = 10, db: Session = Depends(get_db), current_admin: User = Depends(admin_required)):

    shipments = (
        db.query(Shipment)
        .offset(skip)
        .limit(limit)
        .all()
    )

    return shipments

# view shipment by id

@router.get(
    "/shipments/{shipment_id}",
    response_model=ShipmentResponse
)
def get_shipment(
    shipment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    shipment = db.query(Shipment).filter(
        Shipment.id == shipment_id
    ).first()

    if not shipment:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    if current_user.role.lower() == "customer":

        package = db.query(Package).filter(
            Package.id == shipment.package_id
        ).first()

        customer = db.query(Customer).filter(
            Customer.id == package.customer_id
        ).first()

        if customer.user_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="Access denied"
            )

    return shipment


# view my shipments

@router.get(
    "/my-shipments",
    response_model=list[ShipmentResponse]
)
def get_my_shipments(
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

    shipments = (
        db.query(Shipment)
        .join(Package)
        .filter(
            Package.customer_id == customer.id
        )
        .all()
    )

    return shipments


# update shipment status

@router.put(
    "/shipments/{shipment_id}",
    response_model=ShipmentResponse
)
def update_shipment_status(
    shipment_id: int,
    shipment_data: ShipmentUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(admin_required)
):

    shipment = db.query(Shipment).filter(
        Shipment.id == shipment_id
    ).first()

    if not shipment:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    if shipment.shipment_status == ShipmentStatus.delivered:

        raise HTTPException(
            status_code=400,
            detail="Delivered shipment cannot be modified"
        )

    shipment.shipment_status = shipment_data.shipment_status

    if shipment_data.shipment_status == ShipmentStatus.delivered:
        shipment.delivered_at = datetime.utcnow()

    db.commit()

    db.refresh(shipment)

    return shipment


# delete shipment

@router.delete(
    "/shipments/{shipment_id}",
    response_model=MessageResponse
)
def delete_shipment(
    shipment_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(admin_required)
):

    shipment = db.query(Shipment).filter(
        Shipment.id == shipment_id
    ).first()

    if not shipment:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    if shipment.shipment_status == ShipmentStatus.delivered:

        raise HTTPException(
            status_code=400,
            detail="Delivered shipment cannot be deleted"
        )

    db.delete(shipment)

    db.commit()

    return {
        "message": "Shipment deleted successfully"
    }