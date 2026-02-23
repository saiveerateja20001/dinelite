-- ============================================
-- ClassyBites Database Initialization
-- ============================================

-- ============================================
-- MENU_ITEMS Table (Menu Service)
-- ============================================
CREATE TABLE IF NOT EXISTS menu_items (
    id SERIAL PRIMARY KEY,
    
    name VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    price DECIMAL(10, 2) NOT NULL,
    
    available BOOLEAN DEFAULT TRUE,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- ORDERS Table (Order Service)
-- ============================================
CREATE TABLE IF NOT EXISTS orders (
    id SERIAL PRIMARY KEY,
    
    order_id VARCHAR(20) NOT NULL UNIQUE,
    customer_name VARCHAR(255) NOT NULL,
    
    status VARCHAR(20) DEFAULT 'pending',
    
    total_price DECIMAL(10, 2) NOT NULL,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- ORDER_ITEMS Table (Join Table)
-- ============================================
CREATE TABLE IF NOT EXISTS order_items (
    id SERIAL PRIMARY KEY,
    
    order_id INT NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    menu_item_id INT NOT NULL,
    
    quantity INT NOT NULL,
    price_at_order DECIMAL(10, 2) NOT NULL,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- Indexes for Performance
-- ============================================
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
CREATE INDEX IF NOT EXISTS idx_orders_created_at ON orders(created_at);
CREATE INDEX IF NOT EXISTS idx_order_items_order_id ON order_items(order_id);

-- ============================================
-- Sample Data (Optional - Version 1)
-- ============================================
INSERT INTO menu_items (name, description, price, available) VALUES
    ('Grilled Salmon', 'Fresh Atlantic salmon with seasonal vegetables', 24.99, true),
    ('Ribeye Steak', 'Premium grass-fed beef, perfectly seared', 32.50, true),
    ('Lobster Bisque', 'Creamy lobster soup with croutons', 18.99, true),
    ('Caesar Salad', 'Crisp romaine with parmesan and homemade dressing', 14.99, true),
    ('Chocolate Lava Cake', 'Warm chocolate cake with molten center', 12.99, true),
    ('Pan-Seared Branzino', 'Mediterranean sea bass with lemon herb butter', 28.00, true),
    ('Truffle Risotto', 'Creamy arborio rice with truffle oil and mushrooms', 22.50, true),
    ('Grilled Lamb Chops', 'Herb-marinated lamb chops, served with mint jus', 29.99, true)
ON CONFLICT (name) DO NOTHING;

-- ============================================
-- Grant Permissions
-- ============================================
-- The app user already has basic permissions via Dockerfile ENV
-- Additional granular permissions can be set here if needed
