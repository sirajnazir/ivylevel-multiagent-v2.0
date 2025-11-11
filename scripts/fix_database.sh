#!/bin/bash
set -e

echo "Fixing database..."

cd "$(dirname "$0")/../backend"

if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

echo "Testing database connection..."
if psql "$DATABASE_URL" -c "SELECT version();" > /dev/null 2>&1; then
    echo "✓ Database connected"
else
    echo "✗ Database connection failed"
    exit 1
fi

echo "Creating users table if not exists..."
psql "$DATABASE_URL" <<EOF
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    role VARCHAR(50) NOT NULL DEFAULT 'student',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
EOF

echo "✓ Users table ready"

echo "Creating test accounts..."
psql "$DATABASE_URL" <<EOF
INSERT INTO users (email, password_hash, first_name, last_name, role, is_active)
VALUES
  ('new-huda@ivylevel.com', '\$2b\$12\$8rKJ9XGVqMxKjN5LqPQmH.ZEJLKz9Y6Z5YmH4QxQwKqXzLqE5qH5K', 'Huda', 'New', 'student', TRUE),
  ('coach@ivylevel.com', '\$2b\$12\$8rKJ9XGVqMxKjN5LqPQmH.ZEJLKz9Y6Z5YmH4QxQwKqXzLqE5qH5K', 'Test', 'Coach', 'coach', TRUE),
  ('admin@ivylevel.com', '\$2b\$12\$8rKJ9XGVqMxKjN5LqPQmH.ZEJLKz9Y6Z5YmH4QxQwKqXzLqE5qH5K', 'Admin', 'User', 'admin', TRUE)
ON CONFLICT (email) DO NOTHING;
EOF

echo "✓ Test accounts created (password: huda2025!)"
echo ""
echo "Database setup complete!"
