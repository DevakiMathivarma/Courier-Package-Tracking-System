from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session

from app.db import get_db

from app.models import User

from app.schema.schema import (
    UserCreate,
    UserResponse,
    LoginRequest,
    Token
)

from app.auth import (
    hash_password,
    authenticate_user,
    create_access_token,
    admin_required
)


router = APIRouter(
    tags=["User_Routes"]
)


# create user

@router.post("/users",response_model=UserResponse)
def create_user(user: UserCreate,db: Session = Depends(get_db),current_admin: User = Depends(admin_required)):

    existing_user = db.query(User).filter(
        User.username == user.username
    ).first()

    if existing_user:

        raise HTTPException(
            status_code=400,
            detail="Username already exists"
        )

    existing_email = db.query(User).filter(
        User.email == user.email
    ).first()

    if existing_email:

        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    new_user = User(
        username=user.username,
        email=user.email,
        password=hash_password(
            user.password
        ),
        role=user.role
    )

    db.add(new_user)

    db.commit()

    db.refresh(new_user)

    return new_user


# login

@router.post("/login",response_model=Token)
def login(request: LoginRequest,db: Session = Depends(get_db)):

    user = authenticate_user(
        request.username,
        request.password,
        db
    )

    if not user:

        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    access_token = create_access_token(
        {
            "user_id": user.id,
            "role": user.role
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# view users

@router.get( "/users", response_model=list[UserResponse])
def get_users(db: Session = Depends(get_db),current_admin: User = Depends(admin_required)):

    return db.query(User).all()