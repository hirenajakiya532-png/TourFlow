from datetime import date, datetime


class TourPass:
    def __init__(
        self,
        pass_id,
        guest_name,
        wallet_id,
        pass_type,
        start_date,
        end_date,
        status="ACTIVE",
    ):
        if not isinstance(pass_id, str) or pass_id.strip() == "":
            raise ValueError("Pass ID must be a non-empty string.")
        if not isinstance(guest_name, str) or guest_name.strip() == "":
            raise ValueError("Guest name must be a non-empty string.")
        if not isinstance(wallet_id, int) or isinstance(wallet_id, bool):
            raise ValueError("Wallet ID must be an integer.")
        if wallet_id <= 0:
            raise ValueError("Wallet ID must be greater than 0.")
        if not isinstance(pass_type, str):
            raise ValueError("Pass type must be a string.")

        clean_pass_type = pass_type.strip().upper()
        if clean_pass_type != "ENTRY" and clean_pass_type != "STAY":
            raise ValueError("Pass type must be ENTRY or STAY.")

        if isinstance(start_date, datetime) or not isinstance(start_date, date):
            raise ValueError("Start date must be a date object.")
        if isinstance(end_date, datetime) or not isinstance(end_date, date):
            raise ValueError("End date must be a date object.")
        if end_date < start_date:
            raise ValueError("End date cannot be before start date.")
        if clean_pass_type == "ENTRY" and end_date != start_date:
            raise ValueError("ENTRY pass must have the same start and end date.")
        if clean_pass_type == "STAY" and end_date == start_date:
            raise ValueError("STAY pass must cover more than one day.")

        if status != "ACTIVE" and status != "CANCELLED" and status != "EXPIRED":
            raise ValueError("Status must be ACTIVE, CANCELLED, or EXPIRED.")

        self.pass_id = pass_id.strip()
        self.guest_name = guest_name.strip()
        self.wallet_id = wallet_id
        self.pass_type = clean_pass_type
        self.start_date = start_date
        self.end_date = end_date
        self.status = status

    def is_valid_on(self, check_date):
        if isinstance(check_date, datetime) or not isinstance(check_date, date):
            raise ValueError("Check date must be a date object.")

        if self.status != "ACTIVE":
            return False
        if self.start_date <= check_date <= self.end_date:
            return True
        return False

    def cancel(self):
        if self.status == "CANCELLED" or self.status == "EXPIRED":
            raise ValueError("Cancelled or expired passes cannot be cancelled.")
        self.status = "CANCELLED"

    def mark_expired(self, current_date):
        if isinstance(current_date, datetime) or not isinstance(current_date, date):
            raise ValueError("Current date must be a date object.")

        if self.status == "ACTIVE" and current_date > self.end_date:
            self.status = "EXPIRED"


class PassManager:
    def __init__(self):
        self.passes = {}

    def issue_pass(self, tour_pass):
        if tour_pass.pass_id in self.passes:
            raise ValueError("Pass ID already exists.")
        self.passes[tour_pass.pass_id] = tour_pass

    def get_pass(self, pass_id):
        if pass_id not in self.passes:
            raise ValueError("Pass not found.")
        return self.passes[pass_id]


if __name__ == "__main__":
    manager = PassManager()

    entry_pass = TourPass(
        "PASS-101",
        "Ravi",
        1,
        "entry",
        date(2026, 12, 25),
        date(2026, 12, 25),
    )
    manager.issue_pass(entry_pass)
    print("ENTRY pass on Dec 25:", entry_pass.is_valid_on(date(2026, 12, 25)))
    print("ENTRY pass on Dec 26:", entry_pass.is_valid_on(date(2026, 12, 26)))

    stay_pass = TourPass(
        "PASS-102",
        "Priya",
        2,
        "stay",
        date(2026, 12, 25),
        date(2026, 12, 27),
    )
    manager.issue_pass(stay_pass)
    print("STAY pass on Dec 26:", stay_pass.is_valid_on(date(2026, 12, 26)))
    print("STAY pass on Dec 28:", stay_pass.is_valid_on(date(2026, 12, 28)))

    stay_pass.cancel()
    print("Cancelled STAY pass status:", stay_pass.status)
    print(
        "Cancelled STAY pass on Dec 26:",
        stay_pass.is_valid_on(date(2026, 12, 26)),
    )

    entry_pass.mark_expired(date(2026, 12, 26))
    print("Expired ENTRY pass status:", entry_pass.status)

    try:
        duplicate_pass = TourPass(
            "PASS-101",
            "Another Guest",
            3,
            "ENTRY",
            date(2026, 12, 25),
            date(2026, 12, 25),
        )
        manager.issue_pass(duplicate_pass)
    except ValueError as error:
        print("Duplicate pass test:", error)

    try:
        TourPass(
            "PASS-103",
            "Guest",
            3,
            "STAY",
            date(2026, 12, 27),
            date(2026, 12, 26),
        )
    except ValueError as error:
        print("End before start test:", error)

    try:
        TourPass(
            "PASS-104",
            "Guest",
            3,
            "ENTRY",
            date(2026, 12, 25),
            date(2026, 12, 26),
        )
    except ValueError as error:
        print("Multi-day ENTRY test:", error)

    try:
        TourPass(
            "PASS-105",
            "Guest",
            3,
            "STAY",
            date(2026, 12, 25),
            date(2026, 12, 25),
        )
    except ValueError as error:
        print("Same-day STAY test:", error)

    try:
        entry_pass.cancel()
    except ValueError as error:
        print("Cancel expired pass test:", error)
