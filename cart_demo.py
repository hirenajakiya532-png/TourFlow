from decimal import Decimal, InvalidOperation


class MenuItem:
    def __init__(self, item_id, name, price, stock, is_active=True):
        self.id = item_id
        self.name = name

        if isinstance(price, bool) or isinstance(price, float):
            raise ValueError("Price must be a Decimal, string, or integer.")
        if not isinstance(price, (Decimal, str, int)):
            raise ValueError("Price must be a Decimal, string, or integer.")

        try:
            self.price = Decimal(str(price))
        except (InvalidOperation, ValueError):
            raise ValueError("Price is not valid.")

        if not self.price.is_finite() or self.price <= 0:
            raise ValueError("Price must be greater than 0.")

        if not isinstance(stock, int) or isinstance(stock, bool):
            raise ValueError("Stock must be an integer.")
        if stock < 0:
            raise ValueError("Stock cannot be negative.")

        self.stock = stock
        self.is_active = is_active


class Cart:
    def __init__(self):
        self.items = {}

    def add_item(self, item, qty):
        if not item.is_active:
            raise ValueError("Inactive items cannot be added.")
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

    def update_quantity(self, item_id, new_qty):
        if item_id not in self.items:
            raise ValueError("Item is not in the cart.")

        item = self.items[item_id]["item"]
        if not item.is_active:
            raise ValueError("Inactive items cannot be updated.")
        if not isinstance(new_qty, int) or isinstance(new_qty, bool):
            raise ValueError("Quantity must be an integer.")
        if new_qty < 1:
            raise ValueError("Quantity must be at least 1.")
        if new_qty > item.stock:
            raise ValueError("Quantity cannot exceed available stock.")

        self.items[item_id]["qty"] = new_qty

    def remove_item(self, item_id):
        if item_id not in self.items:
            raise ValueError("Item is not in the cart.")
        del self.items[item_id]

    def clear(self):
        self.items.clear()

    def calculate_total(self):
        total = Decimal("0.00")
        for cart_item in self.items.values():
            total += cart_item["item"].price * cart_item["qty"]
        return total


if __name__ == "__main__":
    pizza = MenuItem(1, "Pizza", "250.00", 5)
    juice = MenuItem(2, "Juice", "80.00", 10)
    pasta = MenuItem(3, "Pasta", "120.00", 4, is_active=False)

    cart = Cart()
    cart.add_item(pizza, 2)
    print("After add:", cart.calculate_total())

    cart.add_item(pizza, 1)
    print("After duplicate add:", cart.calculate_total())

    cart.update_quantity(pizza.id, 4)
    print("After update:", cart.calculate_total())

    cart.remove_item(pizza.id)
    print("After remove:", cart.calculate_total())

    cart.add_item(juice, 2)
    print("Before clear:", cart.calculate_total())

    cart.clear()
    print("After clear:", cart.calculate_total())

    try:
        cart.add_item(pasta, 1)
    except ValueError as error:
        print("Inactive item test:", error)

    try:
        cart.add_item(pizza, 6)
    except ValueError as error:
        print("Stock limit test:", error)
