CREATE TABLE users (
        id INTEGER NOT NULL, 
        username VARCHAR NOT NULL, 
        email VARCHAR NOT NULL, 
        password VARCHAR NOT NULL, 
        role VARCHAR, 
        created_at DATETIME, 
        PRIMARY KEY (id), 
        UNIQUE (username), 
        UNIQUE (email)
)



CREATE TABLE customers (
        id INTEGER NOT NULL, 
        name VARCHAR NOT NULL, 
        email VARCHAR NOT NULL, 
        phone VARCHAR NOT NULL, 
        address VARCHAR NOT NULL, 
        user_id INTEGER, 
        is_deleted INTEGER, 
        created_at DATETIME, 
        PRIMARY KEY (id), 
        UNIQUE (email), 
        FOREIGN KEY(user_id) REFERENCES users (id)
)



CREATE TABLE packages (
        id INTEGER NOT NULL, 
        package_name VARCHAR NOT NULL, 
        weight FLOAT NOT NULL, 
        package_type VARCHAR NOT NULL, 
        customer_id INTEGER, 
        is_deleted INTEGER, 
        created_at DATETIME, 
        PRIMARY KEY (id), 
        FOREIGN KEY(customer_id) REFERENCES customers (id)
)



CREATE TABLE shipments (
        id INTEGER NOT NULL, 
        package_id INTEGER, 
        shipment_status VARCHAR(16) NOT NULL, 
        created_at DATETIME, 
        delivered_at DATETIME, 
        PRIMARY KEY (id), 
        UNIQUE (package_id), 
        FOREIGN KEY(package_id) REFERENCES packages (id)
)



CREATE TABLE tracking (
        id INTEGER NOT NULL, 
        tracking_id VARCHAR NOT NULL, 
        current_location VARCHAR NOT NULL, 
        updated_time DATETIME, 
        shipment_id INTEGER, 
        PRIMARY KEY (id), 
        UNIQUE (tracking_id), 
        FOREIGN KEY(shipment_id) REFERENCES shipments (id)
)