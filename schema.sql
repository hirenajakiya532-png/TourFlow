-- Wallets store one balance for each owner.
CREATE TABLE wallets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    owner_name VARCHAR(100) NOT NULL,
    balance DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_wallet_balance_non_negative CHECK (balance >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Menu items store the current price, stock, and active status.
CREATE TABLE menu_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    stock INT NOT NULL DEFAULT 0,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_menu_price_positive CHECK (price > 0),
    CONSTRAINT chk_menu_stock_non_negative CHECK (stock >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Orders store the payment status and total for one wallet checkout.
CREATE TABLE orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_code VARCHAR(50) NOT NULL UNIQUE,
    wallet_id INT NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL,
    status ENUM('PENDING', 'PAID', 'FAILED', 'CANCELLED')
        NOT NULL DEFAULT 'PENDING',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_order_total_non_negative CHECK (total_amount >= 0),
    CONSTRAINT fk_orders_wallet
        FOREIGN KEY (wallet_id) REFERENCES wallets(id)
        ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Order items keep the quantity and price at the time of checkout.
CREATE TABLE order_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    menu_item_id INT NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    CONSTRAINT uq_order_item UNIQUE (order_id, menu_item_id),
    CONSTRAINT chk_order_item_quantity_positive CHECK (quantity >= 1),
    CONSTRAINT chk_order_item_unit_price_positive CHECK (unit_price > 0),
    CONSTRAINT fk_order_items_order
        FOREIGN KEY (order_id) REFERENCES orders(id)
        ON DELETE RESTRICT,
    CONSTRAINT fk_order_items_menu_item
        FOREIGN KEY (menu_item_id) REFERENCES menu_items(id)
        ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Wallet transactions record recharges and debits as append-only history.
CREATE TABLE wallet_transactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    wallet_id INT NOT NULL,
    order_id INT NULL,
    txn_type ENUM('RECHARGE', 'DEBIT') NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    balance_after DECIMAL(10, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_wallet_transaction_amount_positive CHECK (amount > 0),
    CONSTRAINT chk_wallet_transaction_balance_non_negative
        CHECK (balance_after >= 0),
    CONSTRAINT fk_wallet_transactions_wallet
        FOREIGN KEY (wallet_id) REFERENCES wallets(id)
        ON DELETE RESTRICT,
    CONSTRAINT fk_wallet_transactions_order
        FOREIGN KEY (order_id) REFERENCES orders(id)
        ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Audit logs record successful and failed checkout attempts.
CREATE TABLE audit_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_code VARCHAR(50) NULL,
    wallet_id INT NULL,
    total_amount DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    status ENUM('SUCCESS', 'FAILED') NOT NULL,
    reason VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_audit_total_non_negative CHECK (total_amount >= 0),
    CONSTRAINT fk_audit_logs_wallet
        FOREIGN KEY (wallet_id) REFERENCES wallets(id)
        ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Tour passes store entry or stay validity and lifecycle status.
CREATE TABLE tour_passes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    pass_code VARCHAR(50) NOT NULL UNIQUE,
    guest_name VARCHAR(100) NOT NULL,
    wallet_id INT NOT NULL,
    pass_type ENUM('ENTRY', 'STAY') NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    status ENUM('ACTIVE', 'CANCELLED', 'EXPIRED')
        NOT NULL DEFAULT 'ACTIVE',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_tour_pass_dates CHECK (
        (pass_type = 'ENTRY' AND end_date = start_date)
        OR
        (pass_type = 'STAY' AND end_date > start_date)
    ),
    CONSTRAINT fk_tour_passes_wallet
        FOREIGN KEY (wallet_id) REFERENCES wallets(id)
        ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
