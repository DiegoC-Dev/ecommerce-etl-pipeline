DROP TABLE IF EXISTS purchase_products;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS purchases;

CREATE TABLE products (
    id INT PRIMARY KEY,
    name VARCHAR(255),
    description TEXT,
    price FLOAT,
    category VARCHAR(255),
    created_at DATE
);

CREATE TABLE purchases (
    id VARCHAR(255) PRIMARY KEY,
    status VARCHAR(50),
    credit_card_type VARCHAR(50),
    purchase_date DATE
);

CREATE TABLE purchase_products (
    purchase_id VARCHAR(255) REFERENCES purchases(id),
    product_id INT REFERENCES products(id),
    quantity INT,
    PRIMARY KEY (purchase_id, product_id)
);
