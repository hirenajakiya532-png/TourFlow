# TourFlow (v1)

TourFlow is a backend logic and relational database prototype for connected dining cart, cashless wallet, checkout/audit logging, and entry/stay pass rules. It uses Python with `decimal.Decimal` and `datetime.date`, plus MySQL 8.0+ / MariaDB with `InnoDB` tables.

The current version is a small learning prototype. It demonstrates core business rules and database constraints without a frontend or server application.

## Scope v1

Implemented:

- Cart item add, duplicate-add, quantity update, remove, clear, and total calculation.
- Wallet recharge, deduction, transaction records, and balance validation.
- Checkout validation, stock deduction, cart clearing, and success/failure audit logs.
- Entry and stay pass validation, validity checks, cancellation, and expiry.
- MySQL/MariaDB schema, sample data, practical SELECT queries, and commented constraint tests.

Intentionally out of scope:

- Frontend UI
- REST API
- Real payment gateway
- SMS or OTP
- Mobile app
- Deployment or Docker

## Repository Structure

| File | Purpose |
|---|---|
| `AI_RULES.md` | Project role, scope, and working rules |
| `SPEC.md` | Locked business rules and database contract |
| `cart_demo.py` | `MenuItem` and `Cart` OOP demo |
| `wallet_demo.py` | `Wallet` recharge/deduct demo |
| `checkout_demo.py` | Checkout validation and audit logging demo |
| `pass_demo.py` | `TourPass` and `PassManager` demo |
| `schema.sql` | Seven MySQL/MariaDB tables and constraints |
| `queries.sql` | Sample data, SELECT queries, and commented negative tests |
| `.gitignore` | Ignores Python cache and compiled files |

## How to Run Locally

### Python demos

Python 3 standard library only is required. No `pip install` is needed.

```text
python cart_demo.py
python wallet_demo.py
python checkout_demo.py
python pass_demo.py
```

Run these commands from the repository root.

### Database

1. In MySQL / XAMPP phpMyAdmin, create database `tourflow_db`.
2. Select `tourflow_db`, then import `schema.sql` first.
3. Import `queries.sql` once. Its sample IDs are hardcoded, so importing it again can cause duplicate-key errors.
4. In the SQL tab, uncomment one Section 3 query at a time to verify that the expected constraint failure occurs.

## Verified Edge Cases & Test Summary

Python demos verify:

- Float, boolean, invalid text, `NaN`, infinity, negative, and non-positive values are blocked where required.
- Checkout re-checks live stock and active status before wallet or stock mutation.
- Duplicate `order_id` is checked before the empty-cart check.
- `ENTRY` passes require one day; `STAY` passes require multiple days.
- Cancelled passes remain cancelled and are not treated as valid.

Database tests verified on XAMPP phpMyAdmin with MariaDB/MySQL:

- `#4025` for `chk_wallet_balance_non_negative`.
- `#4025` for `chk_tour_pass_dates`.
- `#1451` for `fk_orders_wallet` with `ON DELETE RESTRICT`.

## Known Limitations (Planned for v2)

- `checkout_demo.py` does not strip whitespace before its duplicate `order_id` check, so `" ORD-101 "` differs from `"ORD-101"`.
- `pass_demo.py` `get_pass()` does not strip whitespace before dictionary lookup. Wallet existence is enforced by `schema.sql`, not inside `TourPass`.
- `wallet_demo.py` repeats `Decimal` conversion logic and does not yet enforce a two-decimal-place limit.
- `schema.sql` does not enforce cross-column `txn_type` versus `order_id` rules or cross-table wallet matching between `orders` and `wallet_transactions`. `NOT NULL` does not reject empty strings.
- `queries.sql` `SUM()` returns `NULL` when there are zero `PAID` orders; backend code should use `COALESCE`.
- Concurrency and row-level locking with `transaction.atomic()` / `SELECT ... FOR UPDATE` are planned for the Django/MySQL v2 backend.
