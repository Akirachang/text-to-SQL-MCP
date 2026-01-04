-- Dummy E-commerce Database for Testing text-to-SQL MCP Server

-- ============================================================================
-- SCHEMA: E-commerce Database
-- ============================================================================

-- Users table
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    full_name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    country VARCHAR(50)
);

-- Categories table
CREATE TABLE categories (
    category_id SERIAL PRIMARY KEY,
    category_name VARCHAR(50) NOT NULL UNIQUE,
    description TEXT
);

-- Products table
CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    category_id INTEGER REFERENCES categories(category_id),
    price DECIMAL(10, 2) NOT NULL,
    stock_quantity INTEGER NOT NULL DEFAULT 0,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Orders table
CREATE TABLE orders (
    order_id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(user_id),
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_amount DECIMAL(10, 2) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    shipping_address TEXT
);

-- Order items table (many-to-many relationship between orders and products)
CREATE TABLE order_items (
    order_item_id SERIAL PRIMARY KEY,
    order_id INTEGER REFERENCES orders(order_id) ON DELETE CASCADE,
    product_id INTEGER REFERENCES products(product_id),
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    subtotal DECIMAL(10, 2) NOT NULL
);

-- Reviews table
CREATE TABLE reviews (
    review_id SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES products(product_id) ON DELETE CASCADE,
    user_id INTEGER REFERENCES users(user_id),
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- SAMPLE DATA
-- ============================================================================

-- Insert Users
INSERT INTO users (username, email, full_name, country) VALUES
('johndoe', 'john.doe@email.com', 'John Doe', 'USA'),
('janesmith', 'jane.smith@email.com', 'Jane Smith', 'Canada'),
('bobwilson', 'bob.wilson@email.com', 'Bob Wilson', 'UK'),
('alicejones', 'alice.jones@email.com', 'Alice Jones', 'Australia'),
('charliebrwn', 'charlie.brown@email.com', 'Charlie Brown', 'USA'),
('emilydavis', 'emily.davis@email.com', 'Emily Davis', 'Canada'),
('frankwhite', 'frank.white@email.com', 'Frank White', 'USA'),
('gracehall', 'grace.hall@email.com', 'Grace Hall', 'UK'),
('henryking', 'henry.king@email.com', 'Henry King', 'Australia'),
('ivygreen', 'ivy.green@email.com', 'Ivy Green', 'USA');

-- Insert Categories
INSERT INTO categories (category_name, description) VALUES
('Electronics', 'Electronic devices and gadgets'),
('Books', 'Physical and digital books'),
('Clothing', 'Apparel and fashion items'),
('Home & Garden', 'Home improvement and gardening supplies'),
('Sports', 'Sports equipment and accessories'),
('Toys', 'Toys and games for all ages');

-- Insert Products
INSERT INTO products (product_name, category_id, price, stock_quantity, description) VALUES
('Wireless Headphones', 1, 79.99, 50, 'High-quality wireless headphones with noise cancellation'),
('Smartphone Stand', 1, 15.99, 200, 'Adjustable stand for smartphones and tablets'),
('USB-C Cable', 1, 12.99, 150, 'Durable USB-C charging cable, 6ft'),
('Laptop Sleeve', 1, 24.99, 75, 'Protective sleeve for 13-15 inch laptops'),
('The Great Gatsby', 2, 14.99, 100, 'Classic American novel by F. Scott Fitzgerald'),
('Learn Python Programming', 2, 39.99, 60, 'Comprehensive guide to Python for beginners'),
('Cookbook: Quick Meals', 2, 22.99, 80, '100 recipes for busy professionals'),
('Cotton T-Shirt', 3, 19.99, 300, 'Comfortable cotton t-shirt, available in multiple colors'),
('Denim Jeans', 3, 49.99, 120, 'Classic fit denim jeans'),
('Winter Jacket', 3, 89.99, 45, 'Warm winter jacket with hood'),
('Garden Hose', 4, 29.99, 90, '50ft expandable garden hose'),
('LED Desk Lamp', 4, 34.99, 110, 'Adjustable LED desk lamp with USB port'),
('Yoga Mat', 5, 25.99, 140, 'Non-slip yoga mat with carrying strap'),
('Tennis Racket', 5, 79.99, 35, 'Professional-grade tennis racket'),
('LEGO Building Set', 6, 59.99, 70, '500-piece creative building set'),
('Board Game: Strategy', 6, 34.99, 85, 'Popular strategy board game for 2-4 players');

-- Insert Orders
INSERT INTO orders (user_id, order_date, total_amount, status, shipping_address) VALUES
(1, '2025-01-15 10:30:00', 95.98, 'delivered', '123 Main St, New York, NY 10001'),
(2, '2025-01-16 14:20:00', 79.99, 'delivered', '456 Oak Ave, Toronto, ON M5V 2T6'),
(3, '2025-01-18 09:15:00', 147.97, 'shipped', '789 High St, London, UK SW1A 1AA'),
(1, '2025-01-20 16:45:00', 54.98, 'delivered', '123 Main St, New York, NY 10001'),
(4, '2025-01-22 11:00:00', 109.98, 'processing', '321 Beach Rd, Sydney, NSW 2000'),
(5, '2025-01-23 13:30:00', 34.99, 'delivered', '654 Pine St, Los Angeles, CA 90001'),
(6, '2025-01-25 10:00:00', 139.98, 'shipped', '987 Maple Dr, Vancouver, BC V6B 4Y8'),
(7, '2025-01-26 15:20:00', 25.99, 'delivered', '147 Elm St, Chicago, IL 60601'),
(8, '2025-01-28 12:10:00', 89.99, 'processing', '258 King Rd, Manchester, UK M1 1AD'),
(9, '2025-01-29 14:40:00', 59.99, 'pending', '369 Queen St, Melbourne, VIC 3000');

-- Insert Order Items
INSERT INTO order_items (order_id, product_id, quantity, unit_price, subtotal) VALUES
-- Order 1
(1, 1, 1, 79.99, 79.99),
(1, 2, 1, 15.99, 15.99),
-- Order 2
(2, 1, 1, 79.99, 79.99),
-- Order 3
(3, 5, 2, 14.99, 29.98),
(3, 6, 1, 39.99, 39.99),
(3, 7, 1, 22.99, 22.99),
(3, 8, 2, 19.99, 39.98),
(3, 4, 1, 24.99, 24.99),
-- Order 4
(4, 8, 1, 19.99, 19.99),
(4, 12, 1, 34.99, 34.99),
-- Order 5
(5, 13, 1, 25.99, 25.99),
(5, 14, 1, 79.99, 79.99),
(5, 3, 1, 12.99, 12.99),
-- Order 6
(6, 16, 1, 34.99, 34.99),
-- Order 7
(7, 9, 1, 49.99, 49.99),
(7, 10, 1, 89.99, 89.99),
-- Order 8
(8, 13, 1, 25.99, 25.99),
-- Order 9
(9, 10, 1, 89.99, 89.99),
-- Order 10
(10, 15, 1, 59.99, 59.99);

-- Insert Reviews
INSERT INTO reviews (product_id, user_id, rating, comment, created_at) VALUES
(1, 1, 5, 'Amazing sound quality! Best headphones I have owned.', '2025-01-16 12:00:00'),
(1, 2, 5, 'Great noise cancellation, perfect for travel.', '2025-01-17 10:30:00'),
(2, 1, 4, 'Solid stand, works well with my phone.', '2025-01-16 12:30:00'),
(5, 3, 5, 'A timeless classic. Everyone should read this.', '2025-01-19 14:00:00'),
(6, 3, 4, 'Good for beginners, clear explanations.', '2025-01-19 14:15:00'),
(8, 1, 5, 'Very comfortable, fits perfectly.', '2025-01-21 09:00:00'),
(8, 3, 4, 'Good quality for the price.', '2025-01-19 15:00:00'),
(12, 1, 5, 'Excellent lamp, adjustable and bright.', '2025-01-21 09:30:00'),
(13, 5, 5, 'Perfect for yoga, non-slip surface works great!', '2025-01-24 16:00:00'),
(16, 6, 4, 'Fun game, family loves it.', '2025-01-27 11:00:00'),
(9, 7, 5, 'Great fit and quality denim.', '2025-01-28 17:00:00'),
(10, 8, 4, 'Warm and comfortable, but a bit bulky.', '2025-01-29 13:00:00'),
(14, 5, 5, 'Professional quality racket, improved my game!', '2025-01-24 16:15:00'),
(15, 9, 5, 'Kids love it! Hours of creative fun.', '2025-01-30 10:00:00');

-- ============================================================================
-- CREATE INDEXES for better query performance
-- ============================================================================

CREATE INDEX idx_products_category ON products(category_id);
CREATE INDEX idx_orders_user ON orders(user_id);
CREATE INDEX idx_orders_date ON orders(order_date);
CREATE INDEX idx_order_items_order ON order_items(order_id);
CREATE INDEX idx_order_items_product ON order_items(product_id);
CREATE INDEX idx_reviews_product ON reviews(product_id);
CREATE INDEX idx_reviews_user ON reviews(user_id);

-- ============================================================================
-- HELPFUL VIEWS
-- ============================================================================

-- View: Order summary with customer info
CREATE VIEW order_summary AS
SELECT
    o.order_id,
    u.username,
    u.email,
    o.order_date,
    o.total_amount,
    o.status,
    COUNT(oi.order_item_id) as item_count
FROM orders o
JOIN users u ON o.user_id = u.user_id
LEFT JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY o.order_id, u.username, u.email, o.order_date, o.total_amount, o.status
ORDER BY o.order_date DESC;

-- View: Product ratings
CREATE VIEW product_ratings AS
SELECT
    p.product_id,
    p.product_name,
    c.category_name,
    COUNT(r.review_id) as review_count,
    ROUND(AVG(r.rating)::numeric, 2) as average_rating
FROM products p
LEFT JOIN reviews r ON p.product_id = r.product_id
LEFT JOIN categories c ON p.category_id = c.category_id
GROUP BY p.product_id, p.product_name, c.category_name
ORDER BY average_rating DESC NULLS LAST;

-- ============================================================================
-- COMPLETION MESSAGE
-- ============================================================================

DO $$
BEGIN
    RAISE NOTICE '✓ Test database initialized successfully!';
    RAISE NOTICE '✓ Created 6 tables: users, categories, products, orders, order_items, reviews';
    RAISE NOTICE '✓ Inserted sample data: 10 users, 6 categories, 16 products, 10 orders, 20 order items, 14 reviews';
    RAISE NOTICE '✓ Created 2 helpful views: order_summary, product_ratings';
    RAISE NOTICE '✓ Database is ready for text-to-SQL queries!';
END $$;
