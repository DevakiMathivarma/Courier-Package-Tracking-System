from sqlalchemy import func, desc, text
from sqlalchemy.orm import Session

from app.models import (
    Customer,
    Package,
    Shipment,
    ShipmentStatus
)


# 1. customers with highest shipments
def customers_with_highest_shipments(db: Session):

    return (
        db.query(
            Customer.id,
            Customer.name,
            func.count(Shipment.id).label("total_shipments")
        )
        .join(Package, Customer.id == Package.customer_id)
        .join(Shipment, Package.id == Shipment.package_id)
        .group_by(Customer.id, Customer.name)
        .order_by(desc("total_shipments"))
        .all()
    )


# 2. total delivered packages
def total_delivered_packages(db: Session):

    return (
        db.query(func.count(Shipment.id))
        .filter(
            Shipment.shipment_status ==
            ShipmentStatus.delivered
        )
        .scalar()
    )


# 3. pending shipments
def pending_shipments(db: Session):

    return (
        db.query(Shipment)
        .filter(
            Shipment.shipment_status ==
            ShipmentStatus.pending
        )
        .all()
    )


# 4. monthly shipment report
def monthly_shipment_report(db: Session):

    return db.execute(
        text(
            """
            SELECT
                strftime('%Y', created_at) AS year,
                strftime('%m', created_at) AS month,
                COUNT(*) AS total_shipments
            FROM shipments
            GROUP BY year, month
            ORDER BY year, month
            """
        )
    ).fetchall()


# 5. average delivery time
def average_delivery_time(db: Session):

    return db.execute(
        text(
            """
            SELECT
                AVG(
                    (julianday(delivered_at) -
                     julianday(created_at)) * 24
                ) AS average_delivery_hours
            FROM shipments
            WHERE delivered_at IS NOT NULL
            """
        )
    ).scalar()


# 6. rank customers by shipment count
def rank_customers_by_shipments(db: Session):

    return db.execute(
        text(
            """
            SELECT
                customer_id,
                customer_name,
                shipment_count,
                RANK() OVER(
                    ORDER BY shipment_count DESC
                ) AS customer_rank
            FROM
            (
                SELECT
                    c.id AS customer_id,
                    c.name AS customer_name,
                    COUNT(s.id) AS shipment_count
                FROM customers c
                JOIN packages p
                    ON c.id = p.customer_id
                JOIN shipments s
                    ON p.id = s.package_id
                GROUP BY c.id, c.name
            ) ranked_customers
            """
        )
    ).fetchall()