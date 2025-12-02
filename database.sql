-- Fitness & Bodybuilding Coaching Website Database Schema
-- PostgreSQL Database Setup

-- Create database (run this separately if needed)
-- CREATE DATABASE fitness_coaching;

-- Users table for authentication and access control
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    phone VARCHAR(20),
    access_level VARCHAR(20) DEFAULT 'basic' CHECK (access_level IN ('basic', 'pro', 'vip')),
    is_active BOOLEAN DEFAULT true,
    is_admin BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Packages table for training packages, meal plans, etc.
CREATE TABLE IF NOT EXISTS packages (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    package_type VARCHAR(50) NOT NULL CHECK (package_type IN ('video', 'meal_plan', 'one_on_one', 'combo')),
    access_level VARCHAR(20) NOT NULL CHECK (access_level IN ('basic', 'pro', 'vip')),
    price_usd DECIMAL(10,2) NOT NULL,
    price_usdt DECIMAL(10,2) NOT NULL,
    content_url TEXT, -- For video links, PDF downloads, etc.
    zoom_link TEXT, -- For 1-on-1 sessions
    duration_days INTEGER DEFAULT 30, -- Access duration in days
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Payments table for transaction tracking
CREATE TABLE IF NOT EXISTS payments (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    package_id INTEGER REFERENCES packages(id) ON DELETE CASCADE,
    payment_method VARCHAR(20) NOT NULL CHECK (payment_method IN ('tron', 'paypal')),
    transaction_id VARCHAR(255) UNIQUE NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    currency VARCHAR(10) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'completed', 'failed', 'refunded')),
    tron_wallet_address VARCHAR(100), -- For TRON payments
    paypal_payment_id VARCHAR(100), -- For PayPal payments
    blockchain_hash VARCHAR(255), -- For TRON transaction hash
    payment_data JSONB, -- Additional payment metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- User package access table (many-to-many relationship)
CREATE TABLE IF NOT EXISTS user_package_access (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    package_id INTEGER REFERENCES packages(id) ON DELETE CASCADE,
    payment_id INTEGER REFERENCES payments(id) ON DELETE CASCADE,
    access_granted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    access_expires_at TIMESTAMP,
    is_active BOOLEAN DEFAULT true,
    UNIQUE(user_id, package_id, payment_id)
);

-- Sessions table for user login sessions
CREATE TABLE IF NOT EXISTS user_sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    session_token VARCHAR(255) UNIQUE NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Admin settings table
CREATE TABLE IF NOT EXISTS admin_settings (
    id SERIAL PRIMARY KEY,
    setting_key VARCHAR(100) UNIQUE NOT NULL,
    setting_value TEXT,
    description TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_payments_user_id ON payments(user_id);
CREATE INDEX IF NOT EXISTS idx_payments_transaction_id ON payments(transaction_id);
CREATE INDEX IF NOT EXISTS idx_payments_status ON payments(status);
CREATE INDEX IF NOT EXISTS idx_user_package_access_user_id ON user_package_access(user_id);
CREATE INDEX IF NOT EXISTS idx_user_package_access_package_id ON user_package_access(package_id);
CREATE INDEX IF NOT EXISTS idx_user_sessions_token ON user_sessions(session_token);
CREATE INDEX IF NOT EXISTS idx_user_sessions_user_id ON user_sessions(user_id);

-- Insert default admin user (password: admin123 - should be changed after installation)
INSERT INTO users (username, email, password_hash, first_name, last_name, access_level, is_admin) 
VALUES ('admin', 'admin@fitnesscoaching.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj6hsxq5S/kS', 'Admin', 'User', 'vip', true)
ON CONFLICT (username) DO NOTHING;

-- Insert default admin settings
INSERT INTO admin_settings (setting_key, setting_value, description) VALUES
('tron_wallet_address', 'TUvSSMkJUuEFKRMSAYAuTeVxJwziXa3LU5', 'TRON wallet address for USDT-TRC20 payments'),
('paypal_email', 'ahmedabaza708@gmail.com', 'PayPal email for payments'),
('site_title', 'Fitness & Bodybuilding Coaching', 'Website title'),
('site_description', 'Professional fitness coaching with personalized training and nutrition plans', 'Website description')
ON CONFLICT (setting_key) DO NOTHING;

-- Insert sample packages
INSERT INTO packages (name, description, package_type, access_level, price_usd, price_usdt, duration_days) VALUES
('Basic Training Videos', 'Access to basic workout videos and exercise tutorials', 'video', 'basic', 29.99, 29.99, 30),
('Pro Training Package', 'Advanced training videos, meal plans, and workout schedules', 'combo', 'pro', 79.99, 79.99, 60),
('VIP Complete Package', 'Everything included: videos, meal plans, 1-on-1 coaching sessions', 'combo', 'vip', 199.99, 199.99, 90),
('Custom Meal Plan', 'Personalized nutrition plan based on your goals', 'meal_plan', 'pro', 49.99, 49.99, 30),
('1-on-1 Coaching Session', 'Personal training session via video call', 'one_on_one', 'vip', 99.99, 99.99, 7)
ON CONFLICT DO NOTHING;

