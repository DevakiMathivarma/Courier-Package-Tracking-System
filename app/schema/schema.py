from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime
from typing import Optional

from app.models import ShipmentStatus

class UserBase(BaseModel):
    username: str
    email: EmailStr


class UserCreate(UserBase):
    password: str
    role: str = "customer"


class UserResponse(UserBase):
    id: int
    role: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

# customer schema

class CustomerBase(BaseModel):
    name: str
    email: EmailStr
    phone: str
    address: str


class CustomerCreate(CustomerBase):
    user_id: int


class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None


class CustomerResponse(CustomerBase):
    id: int
    user_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# package schemas
class PackageBase(BaseModel):
    package_name: str
    weight: float = Field(gt=0)
    package_type: str


class PackageCreate(PackageBase):
    customer_id: int


class PackageUpdate(BaseModel):
    package_name: Optional[str] = None
    weight: Optional[float] = Field(default=None, gt=0)
    package_type: Optional[str] = None


class PackageResponse(PackageBase):
    id: int
    customer_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

# shipment schemas

class ShipmentBase(BaseModel):
    shipment_status: ShipmentStatus = ShipmentStatus.pending


class ShipmentCreate(BaseModel):
    package_id: int


class ShipmentUpdate(BaseModel):
    shipment_status: ShipmentStatus


class ShipmentResponse(BaseModel):
    id: int
    package_id: int
    shipment_status: ShipmentStatus
    created_at: datetime
    delivered_at: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)

# tracking schemas
class TrackingBase(BaseModel):
    tracking_id: str
    current_location: str


class TrackingCreate(TrackingBase):
    shipment_id: int


class TrackingUpdate(BaseModel):
    current_location: str


class TrackingResponse(TrackingBase):
    id: int
    shipment_id: int
    updated_time: datetime

    model_config = ConfigDict(from_attributes=True)

# login schemas
class LoginRequest(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str

# common message schema
class MessageResponse(BaseModel):
    message: str

# Pagination Schema
class PaginationResponse(BaseModel):
    total: int
    page: int
    page_size: int