# SPEC.md — TourFlow (v1)

## 1. Project Goal
TourFlow is a Connected Stay, Dining, Cashless Pass & Wallet System for a resort, waterpark, or zoo setup.
One visitor pass connects entry/exit tracking, a prepaid cashless wallet, dining cart checkout, stock deduction, and audit logs.

## 2. Scope (v1 — Included)
- User & Entry/Stay Pass management (`Unused` -> `Active` -> `Exited`)
- Simulated/dummy Wallet recharge and balance ledger
- Dining Menu and Cart CRUD (Add, View, Update Qty, Remove Item, Clear Cart)
- Wallet Checkout with automatic stock deduction and order price snapshot
- Append-only Wallet Transactions and Audit Logs for dispute tracking
- Basic Admin/Manager summary (daily sales, low stock, ledger)
- Automated tests for happy paths and failure edge cases

## 3. Out of Scope (v1 — Excluded)
- Real payment gateways (Razorpay, UPI live APIs)
- SMS, Email, or WhatsApp OTP notifications
- Heavy frontend frameworks (Angular/React) or mobile apps
- Docker, cloud deployment, or multi-branch setup

## 4. Locked Business Rules
*(Review and update these 5 key decisions based on your VS Code Prompt 1 answers.)*
- **Pass Lifecycle:** A pass starts as `Unused`, becomes `Active` on first entry scan, and becomes `Exited` on exit. An `Exited` or expired pass cannot enter again or place new dining orders.
- **Wallet Recharge & Exit Balance:** Wallet balance can never go below `0`. Recharge amount must be greater than `0`. Remaining wallet balance at exit stays recorded in the wallet ledger; refunds in v1 are dummy/manual entries logged in `wallet_transactions` and `audit_logs`.
- **Cart Rules:** One active cart per user. Adding the same `menu_item` again increases quantity instead of creating a duplicate row. Quantity must be an integer `>= 1` and cannot exceed available stock.
- **Checkout & Stock:** Checkout runs as one single atomic transaction — validate non-empty cart, check wallet balance, check stock, deduct balance, deduct stock, create order with frozen `unit_price`, clear cart, and write audit log. If any step fails, everything rolls back.
- **Order Cancellation & Price Change:** Once placed in v1, orders cannot be edited. If cancelled by Admin/staff, the full amount is refunded back to the wallet and logged in `audit_logs` (stock is restored only if cancelled before kitchen prep). Future menu price changes never affect past orders.

## 5. Critical Edge Cases to Prevent
1. Empty cart checkout must fail with no order row created.
2. Insufficient wallet balance must fail without deducting stock or clearing cart.
3. Out-of-stock or low-stock item must fail without deducting wallet balance.
4. Double-click checkout or two users buying the last 1 item must not oversell or push balance/stock below `0`.
5. Menu item price change after checkout must not change the historical bill total.

## 6. Database Tables (10 Tables — Planned for MySQL)
1. `users` — visitor and staff profiles
2. `passes` — unique pass code, type, status, entry/exit timestamps
3. `wallets` — one wallet per user/pass, current non-negative balance
4. `wallet_transactions` — append-only ledger (`RECHARGE`, `DEBIT`, `REFUND`)
5. `menu_items` — item name, current price, available stock, active status
6. `carts` — active cart linked to user
7. `cart_items` — items inside cart with quantity
8. `orders` — confirmed order header, total amount, status, timestamp
9. `order_items` — snapshot of item, quantity, and frozen `unit_price` at checkout
10. `audit_logs` — who performed what action, entity, reason, timestamp

## 7. Tech Stack & Build Order
- **Stack:** Plain Python OOP first -> Django + MySQL -> `pytest` / Django `TestCase` -> Simple HTML / Django Admin / Postman
- **Parts:**
  1. Part 1: Business Rules & MySQL Schema (`SPEC.md`)
  2. Part 2: Core OOP Logic (Plain Python classes)
  3. Part 3: Pass Lifecycle & Wallet Ledger
  4. Part 4: Dining Cart CRUD & Atomic Checkout
  5. Part 5: Simple UI/API & Manager Summary
  6. Part 6: Automated Testing, Debugging & Interview Prep