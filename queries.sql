-- SECTION 1: Valid Sample Data

-- Add wallets first because other tables reference them.
INSERT INTO wallets (id, owner_name, balance) VALUES
    (1, 'Ravi', 420.00),
    (2, 'Priya', 350.00),
    (3, 'Amit', 0.00);

-- Add menu items before order items.
INSERT INTO menu_items (id, name, price, stock, is_active) VALUES
    (1, 'Pizza', 250.00, 3, TRUE),
    (2, 'Juice', 80.00, 9, TRUE),
    (3, 'Pasta', 120.00, 4, FALSE),
    (4, 'Burger', 150.00, 1, TRUE);

-- Add orders before order items and wallet transactions.
INSERT INTO orders (id, order_code, wallet_id, total_amount, status) VALUES
    (1, 'ORD-101', 1, 580.00, 'PAID'),
    (2, 'ORD-102', 2, 150.00, 'PAID');

-- Add the item lines for each order.
INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price) VALUES
    (1, 1, 2, 250.00),
    (1, 2, 1, 80.00),
    (2, 4, 1, 150.00);

-- Add wallet transactions in chronological order.
INSERT INTO wallet_transactions
    (wallet_id, order_id, txn_type, amount, balance_after)
VALUES
    (1, NULL, 'RECHARGE', 1000.00, 1000.00),
    (1, 1, 'DEBIT', 580.00, 420.00),
    (2, NULL, 'RECHARGE', 500.00, 500.00),
    (2, 2, 'DEBIT', 150.00, 350.00);

-- Add checkout audit records.
INSERT INTO audit_logs
    (order_code, wallet_id, total_amount, status, reason)
VALUES
    ('ORD-101', 1, 580.00, 'SUCCESS', 'Checkout completed.'),
    ('ORD-101', 1, 0.00, 'FAILED', 'Order already paid.'),
    ('ORD-103', 1, 500.00, 'FAILED', 'Not enough balance.'),
    ('ORD-102', 2, 150.00, 'SUCCESS', 'Checkout completed.');

-- Add tour passes last because they reference wallets.
INSERT INTO tour_passes
    (pass_code, guest_name, wallet_id, pass_type, start_date, end_date, status)
VALUES
    ('PASS-101', 'Ravi', 1, 'ENTRY', '2026-12-25', '2026-12-25', 'ACTIVE'),
    ('PASS-102', 'Priya', 2, 'STAY', '2026-12-25', '2026-12-27', 'CANCELLED'),
    ('PASS-103', 'Amit', 3, 'STAY', '2026-12-28', '2026-12-30', 'ACTIVE');


-- SECTION 2: Practical Backend & QA SELECT Queries

-- 1. Show each order with its wallet owner name.
SELECT
    o.id AS order_id,
    o.order_code,
    w.owner_name,
    o.total_amount,
    o.status
FROM orders AS o
INNER JOIN wallets AS w ON o.wallet_id = w.id;

-- 2. Show order line items and calculate each line total.
SELECT
    o.order_code,
    m.name AS menu_item_name,
    oi.quantity,
    oi.unit_price,
    oi.quantity * oi.unit_price AS line_total
FROM order_items AS oi
INNER JOIN orders AS o ON oi.order_id = o.id
INNER JOIN menu_items AS m ON oi.menu_item_id = m.id;

-- 3. Count orders for every wallet, including wallets with zero orders.
SELECT
    w.id AS wallet_id,
    w.owner_name,
    COUNT(o.id) AS order_count
FROM wallets AS w
LEFT JOIN orders AS o ON w.id = o.wallet_id
GROUP BY w.id, w.owner_name;

-- 4. Calculate total revenue from PAID orders.
SELECT
    SUM(total_amount) AS paid_revenue
FROM orders
WHERE status = 'PAID';

-- 5. Calculate total PAID spending for each wallet owner.
SELECT
    w.owner_name,
    SUM(o.total_amount) AS total_spent
FROM wallets AS w
INNER JOIN orders AS o ON w.id = o.wallet_id
WHERE o.status = 'PAID'
GROUP BY w.id, w.owner_name;

-- 6. List active low-stock menu items from least stock to most stock.
SELECT
    id,
    name,
    stock
FROM menu_items
WHERE is_active = TRUE AND stock <= 3
ORDER BY stock ASC;

-- 7. List failed checkout attempts for QA debugging.
SELECT
    order_code,
    wallet_id,
    total_amount,
    reason,
    created_at
FROM audit_logs
WHERE status = 'FAILED';

-- 8. List passes valid on 2026-12-25.
SELECT
    pass_code,
    guest_name,
    pass_type,
    status
FROM tour_passes
WHERE status = 'ACTIVE'
    AND '2026-12-25' BETWEEN start_date AND end_date;


-- SECTION 3: Negative Constraint Test Queries

-- This should trigger chk_wallet_balance_non_negative.
-- INSERT INTO wallets (owner_name, balance) VALUES ('Invalid Wallet', -1.00);

-- This should trigger chk_menu_price_positive.
-- INSERT INTO menu_items (name, price, stock, is_active) VALUES ('Invalid Item', 0.00, 1, TRUE);

-- This should trigger uq_order_item.
-- INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price) VALUES (1, 1, 1, 250.00);

-- This should trigger chk_tour_pass_dates.
-- INSERT INTO tour_passes (pass_code, guest_name, wallet_id, pass_type, start_date, end_date, status)
-- VALUES ('PASS-999', 'Invalid Guest', 1, 'ENTRY', '2026-12-25', '2026-12-26', 'ACTIVE');

-- This should trigger fk_tour_passes_wallet.
-- INSERT INTO tour_passes (pass_code, guest_name, wallet_id, pass_type, start_date, end_date, status)
-- VALUES ('PASS-998', 'Invalid Guest', 999, 'ENTRY', '2026-12-25', '2026-12-25', 'ACTIVE');

-- This should trigger fk_orders_wallet ON DELETE RESTRICT.
-- DELETE FROM wallets WHERE id = 1;
