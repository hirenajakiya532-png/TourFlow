from decimal import Decimal

from cart_demo import MenuItem, Cart
from wallet_demo import Wallet


def add_audit_log(audit_logs, order_id, wallet_id, status, reason, total=None):
    if total is None:
        total = Decimal("0.00")

    audit_entry = {
        "order_id": order_id,
        "wallet_id": wallet_id,
        "total": total,
        "status": status,
        "reason": reason,
    }
    audit_logs.append(audit_entry)


def checkout(cart, wallet, order_id, audit_logs):
    if not isinstance(order_id, str) or order_id.strip() == "":
        reason = "Order ID must be a non-empty string."
        add_audit_log(
            audit_logs,
            order_id,
            wallet.wallet_id,
            "FAILED",
            reason,
        )
        raise ValueError(reason)

    for audit_entry in audit_logs:
        if audit_entry["order_id"] == order_id:
            if audit_entry["status"] == "SUCCESS":
                reason = "Order already paid."
                add_audit_log(
                    audit_logs,
                    order_id,
                    wallet.wallet_id,
                    "FAILED",
                    reason,
                )
                raise ValueError(reason)

    if len(cart.items) == 0:
        reason = "Cart is empty."
        add_audit_log(
            audit_logs,
            order_id,
            wallet.wallet_id,
            "FAILED",
            reason,
        )
        raise ValueError(reason)

    for cart_item in cart.items.values():
        item = cart_item["item"]
        qty = cart_item["qty"]

        if not item.is_active:
            reason = "Cart contains an inactive item."
            add_audit_log(
                audit_logs,
                order_id,
                wallet.wallet_id,
                "FAILED",
                reason,
            )
            raise ValueError(reason)

        if qty > item.stock:
            reason = "Cart quantity exceeds available stock."
            add_audit_log(
                audit_logs,
                order_id,
                wallet.wallet_id,
                "FAILED",
                reason,
            )
            raise ValueError(reason)

    total = cart.calculate_total()
    if total > wallet.balance:
        reason = "Not enough balance."
        add_audit_log(
            audit_logs,
            order_id,
            wallet.wallet_id,
            "FAILED",
            reason,
            total,
        )
        raise ValueError(reason)

    wallet.deduct(total)

    for cart_item in cart.items.values():
        item = cart_item["item"]
        qty = cart_item["qty"]
        item.stock = item.stock - qty

    cart.clear()

    add_audit_log(
        audit_logs,
        order_id,
        wallet.wallet_id,
        "SUCCESS",
        "Checkout completed.",
        total,
    )


if __name__ == "__main__":
    pizza = MenuItem(1, "Pizza", "250.00", 5)
    juice = MenuItem(2, "Juice", "80.00", 10)
    wallet = Wallet(1, "Ravi", "1000.00")
    cart = Cart()
    audit_logs = []

    cart.add_item(pizza, 2)
    cart.add_item(juice, 1)
    checkout(cart, wallet, "ORD-101", audit_logs)
    print("Success wallet balance:", wallet.balance)
    print("Success Pizza stock:", pizza.stock)
    print("Success Juice stock:", juice.stock)
    print("Success cart total:", cart.calculate_total())

    try:
        checkout(cart, wallet, "ORD-101", audit_logs)
    except ValueError as error:
        print("Duplicate order test:", error)

    try:
        checkout(cart, wallet, "ORD-102", audit_logs)
    except ValueError as error:
        print("Empty cart test:", error)

    cart.add_item(pizza, 2)
    try:
        checkout(cart, wallet, "ORD-103", audit_logs)
    except ValueError as error:
        print("Insufficient balance test:", error)
        print("Insufficient balance wallet:", wallet.balance)
        print("Insufficient balance Pizza stock:", pizza.stock)

    cart.clear()
    cart.add_item(juice, 2)
    juice.stock = 1
    try:
        checkout(cart, wallet, "ORD-104", audit_logs)
    except ValueError as error:
        print("Live stock test:", error)
        print("Live stock wallet:", wallet.balance)
        print("Live stock Juice stock:", juice.stock)

    cart.clear()
    cart.add_item(juice, 1)
    juice.is_active = False
    try:
        checkout(cart, wallet, "ORD-105", audit_logs)
    except ValueError as error:
        print("Inactive item test:", error)
        print("Inactive item wallet:", wallet.balance)
        print("Inactive item Juice stock:", juice.stock)

    print("Audit logs:", audit_logs)
