from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session

from app.db import get_db

from app.models import (
    Tracking,
    Shipment,
    User,
    Package,
    Customer
)

from app.schema.schema import (
    TrackingCreate,
    TrackingUpdate,
    TrackingResponse,
    MessageResponse
)

from app.auth import (
    admin_required,
    get_current_user
)


router = APIRouter(
    tags=["Tracking"]
)


# create tracking record

@router.post(
    "/tracking",
    response_model=TrackingResponse
)
def create_tracking(
    tracking: TrackingCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(admin_required)
):

    shipment = db.query(Shipment).filter(
        Shipment.id == tracking.shipment_id
    ).first()

    if not shipment:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    existing_tracking = db.query(Tracking).filter(
        Tracking.tracking_id == tracking.tracking_id
    ).first()

    if existing_tracking:
        raise HTTPException(
            status_code=400,
            detail="Tracking ID already exists"
        )

    new_tracking = Tracking(
        tracking_id=tracking.tracking_id,
        current_location=tracking.current_location,
        shipment_id=tracking.shipment_id
    )

    db.add(new_tracking)

    db.commit()

    db.refresh(new_tracking)

    return new_tracking


# view all tracking records

@router.get("/tracking", response_model=list[TrackingResponse])
def get_tracking_records( skip: int = 0, limit: int = 10, db: Session = Depends(get_db), current_admin: User = Depends(admin_required)):

    tracking_records = (
        db.query(Tracking)
        .offset(skip)
        .limit(limit)
        .all()
    )

    return tracking_records


# search by tracking id

@router.get(
    "/tracking/search/{tracking_id}",
    response_model=TrackingResponse
)
def search_tracking(
    tracking_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    tracking = db.query(Tracking).filter(
        Tracking.tracking_id == tracking_id
    ).first()

    if not tracking:
        raise HTTPException(
            status_code=404,
            detail="Tracking record not found"
        )

    if current_user.role.lower() == "customer":

        shipment = db.query(Shipment).filter(
            Shipment.id == tracking.shipment_id
        ).first()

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

    return tracking


# shipment tracking history

@router.get(
    "/shipments/{shipment_id}/history",
    response_model=list[TrackingResponse]
)
def shipment_history(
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

    tracking_records = db.query(Tracking).filter(
        Tracking.shipment_id == shipment_id
    ).order_by(
        Tracking.updated_time.desc()
    ).all()

    return tracking_records


# update tracking location

@router.put(
    "/tracking/{tracking_id}",
    response_model=TrackingResponse
)
def update_tracking_location(
    tracking_id: int,
    tracking_data: TrackingUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(admin_required)
):

    tracking = db.query(Tracking).filter(
        Tracking.id == tracking_id
    ).first()

    if not tracking:
        raise HTTPException(
            status_code=404,
            detail="Tracking record not found"
        )

    tracking.current_location = tracking_data.current_location

    db.commit()

    db.refresh(tracking)

    return tracking


# delete tracking record

@router.delete(
    "/tracking/{tracking_id}",
    response_model=MessageResponse
)
def delete_tracking(
    tracking_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(admin_required)
):

    tracking = db.query(Tracking).filter(
        Tracking.id == tracking_id
    ).first()

    if not tracking:
        raise HTTPException(
            status_code=404,
            detail="Tracking record not found"
        )

    db.delete(tracking)

    db.commit()

    return {
        "message": "Tracking record deleted successfully"
    }