from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey,Enum as SqlEnum
from sqlalchemy.orm import relationship
from datetime import datetime
from enum import Enum

from app.db import Base


# user table for authentication
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    username = Column(String, unique=True, nullable=False)

    email = Column(String, unique=True, nullable=False)

    password = Column(String, nullable=False)

    role = Column(String, default="customer")

    created_at = Column(DateTime, default=datetime.utcnow)

    customer = relationship(
        "Customer",
        back_populates="user",
        uselist=False
    )


# customer details
class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=False)

    email = Column(String, unique=True, nullable=False)

    phone = Column(String, nullable=False)

    address = Column(String, nullable=False)

    user_id = Column(Integer, ForeignKey("users.id"))

    is_deleted = Column(Integer, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship(
        "User",
        back_populates="customer"
    )

    packages = relationship(
        "Package",
        back_populates="customer",
        cascade="all, delete-orphan"
    )


# package information
class Package(Base):
    __tablename__ = "packages"

    id = Column(Integer, primary_key=True, index=True)

    package_name = Column(String, nullable=False)

    weight = Column(Float, nullable=False)

    package_type = Column(String, nullable=False)

    customer_id = Column(
        Integer,
        ForeignKey("customers.id")
    )

    is_deleted = Column(Integer, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)

    customer = relationship(
        "Customer",
        back_populates="packages"
    )

    shipment = relationship(
        "Shipment",
        back_populates="package",
        uselist=False,
        cascade="all, delete-orphan"
    )


class ShipmentStatus(str, Enum):
    pending = "Pending"
    in_transit = "In Transit"
    out_for_delivery = "Out for Delivery"
    delivered = "Delivered"
    returned = "Returned"
    

# shipment details

class Shipment(Base):
    __tablename__ = "shipments"

    id = Column(Integer, primary_key=True, index=True)

    package_id = Column(
        Integer,
        ForeignKey("packages.id"),
        unique=True
    )

    shipment_status = Column(
        SqlEnum(ShipmentStatus),
        default=ShipmentStatus.pending,
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    delivered_at = Column(DateTime)

    package = relationship(
        "Package",
        back_populates="shipment"
    )

    tracking_updates = relationship(
        "Tracking",
        back_populates="shipment",
        cascade="all, delete-orphan"
    )


# tracking history
class Tracking(Base):
    __tablename__ = "tracking"

    id = Column(Integer, primary_key=True, index=True)

    tracking_id = Column(
        String,
        unique=True,
        nullable=False
    )

    current_location = Column(
        String,
        nullable=False
    )

    updated_time = Column(
        DateTime,
        default=datetime.utcnow
    )

    shipment_id = Column(
        Integer,
        ForeignKey("shipments.id")
    )

    shipment = relationship(
        "Shipment",
        back_populates="tracking_updates"
    )