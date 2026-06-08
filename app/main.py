from fastapi import FastAPI
from app.db import Base, engine, SessionLocal
from app.models import User
from app.auth import hash_password

from app.routes.customer_routes import router as customer_routes
from app.routes.package_routes import router as package_routes
from app.routes.user_routes import router as user_router
from app.routes.shipment_routes import router as shipment_routes
from app.routes.tracking_routes import router as tracking_routes

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(user_router)
app.include_router(customer_routes)
app.include_router(package_routes)
app.include_router(shipment_routes)
app.include_router(tracking_routes)



# create default admin

db = SessionLocal()

admin = db.query(User).filter(
    User.username == "admin"
).first()

if not admin:

    admin = User(
        username="admin",
        email="admin@gmail.com",
        password=hash_password("admin123"),
        role="admin"
    )

    db.add(admin) 

    db.commit()

db.close()