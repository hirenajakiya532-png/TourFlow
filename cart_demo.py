from decimal import Decimal


class MenuItem:
    def __init__(self, item_id, name, price, stock):
        self.id = item_id
        self.name = name
        self.price = Decimal(str(price))
        self.stock = stock


class Cart:
    def __init__(self):
        self.items = {}

    def add_item(self, item, qty):
        if not isinstance(qty, int) or isinstance(qty, bool):
            raise ValueError("Quantity must be an integer.")
        if qty < 1:
            raise ValueError("Quantity must be at least 1.")

        current_qty = 0
        if item.id in self.items:
            current_qty = self.items[item.id]["qty"]

        new_qty = current_qty + qty
        if new_qty > item.stock:
            raise ValueError("Quantity cannot exceed available stock.")

        self.items[item.id] = {"item": item, "qty": new_qty}

    def calculate_total(self):
        total = Decimal("0")
        for cart_item in self.items.values():
            total += cart_item["item"].price * cart_item["qty"]
        return total


if __name__ == "__main__":
    pizza = MenuItem(1, "Pizza", "250.00", 5)
    juice = MenuItem(2, "Juice", "80.00", 10)

    cart = Cart()
    cart.add_item(pizza, 2)
    cart.add_item(pizza, 1)
    cart.add_item(juice, 2)

    print("Cart total:", cart.calculate_total())
