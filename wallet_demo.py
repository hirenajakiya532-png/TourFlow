from decimal import Decimal, InvalidOperation


class Wallet:
    def __init__(self, wallet_id, owner_name, initial_balance="0.00"):
        self.wallet_id = wallet_id
        self.owner_name = owner_name

        if isinstance(initial_balance, bool) or isinstance(initial_balance, float):
            raise ValueError("Initial balance must be a Decimal, string, or integer.")
        if not isinstance(initial_balance, (Decimal, str, int)):
            raise ValueError("Initial balance must be a Decimal, string, or integer.")

        try:
            self.balance = Decimal(str(initial_balance))
        except (InvalidOperation, ValueError):
            raise ValueError("Initial balance is not valid.")

        if not self.balance.is_finite():
            raise ValueError("Initial balance cannot be NaN or Infinity.")
        if self.balance < 0:
            raise ValueError("Initial balance cannot be negative.")

        self.transactions = []

    def validate_amount(self, amount):
        if isinstance(amount, bool) or isinstance(amount, float):
            raise ValueError("Amount must be a Decimal, string, or integer.")
        if not isinstance(amount, (Decimal, str, int)):
            raise ValueError("Amount must be a Decimal, string, or integer.")

        try:
            decimal_amount = Decimal(str(amount))
        except (InvalidOperation, ValueError):
            raise ValueError("Amount is not valid.")

        if not decimal_amount.is_finite():
            raise ValueError("Amount cannot be NaN or Infinity.")
        if decimal_amount <= 0:
            raise ValueError("Amount must be greater than 0.")

        return decimal_amount

    def recharge(self, amount):
        decimal_amount = self.validate_amount(amount)
        self.balance = self.balance + decimal_amount

        transaction = {
            "type": "RECHARGE",
            "amount": decimal_amount,
            "balance_after": self.balance,
        }
        self.transactions.append(transaction)

    def deduct(self, amount):
        decimal_amount = self.validate_amount(amount)
        if decimal_amount > self.balance:
            raise ValueError("Not enough balance.")

        self.balance = self.balance - decimal_amount

        transaction = {
            "type": "DEBIT",
            "amount": decimal_amount,
            "balance_after": self.balance,
        }
        self.transactions.append(transaction)


if __name__ == "__main__":
    wallet = Wallet(1, "Ravi", "0.00")
    print("Initial balance:", wallet.balance)

    wallet.recharge("1000.00")
    print("Balance after recharge:", wallet.balance)

    wallet.deduct("350.00")
    print("Balance after deduction:", wallet.balance)

    try:
        wallet.recharge("-50.00")
    except ValueError as error:
        print("Negative recharge test:", error)

    try:
        wallet.deduct("700.00")
    except ValueError as error:
        print("Overdraft test:", error)

    try:
        wallet.recharge(10.5)
    except ValueError as error:
        print("Float amount test:", error)

    print("Transactions:", wallet.transactions)
