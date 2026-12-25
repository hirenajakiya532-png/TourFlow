from decimal import Decimal
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q


class Wallet(models.Model):
    owner_name = models.CharField(max_length=120)
    balance = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "wallets"
        constraints = [
            models.CheckConstraint(
                check=Q(balance__gte=Decimal("0.00")),
                name="chk_wallet_balance_non_negative",
            ),
            models.CheckConstraint(
                check=~Q(owner_name=""),
                name="chk_wallet_owner_non_empty",
            ),
        ]

    def clean(self):
        if self.owner_name is not None:
            self.owner_name = self.owner_name.strip()
        super().clean()

    def save(self, *args, **kwargs):
        if self.owner_name is not None:
            self.owner_name = self.owner_name.strip()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.owner_name} (Rs. {self.balance})"


class MenuItem(models.Model):
    name = models.CharField(max_length=120, unique=True)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "menu_items"
        constraints = [
            models.CheckConstraint(
                check=Q(price__gt=Decimal("0.00")),
                name="chk_menu_item_price_positive",
            ),
            models.CheckConstraint(
                check=~Q(name=""),
                name="chk_menu_item_name_non_empty",
            ),
        ]

    def clean(self):
        if self.name is not None:
            self.name = self.name.strip()
        super().clean()

    def save(self, *args, **kwargs):
        if self.name is not None:
            self.name = self.name.strip()
        super().save(*args, **kwargs)

    def __str__(self):
        status = "Active" if self.is_active else "Inactive"
        return f"{self.name} (Rs. {self.price}, stock={self.stock}, {status})"


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        PAID = "PAID", "Paid"
        CANCELLED = "CANCELLED", "Cancelled"

    order_code = models.CharField(max_length=40, unique=True)
    wallet = models.ForeignKey(
        Wallet,
        on_delete=models.PROTECT,
        related_name="orders",
    )
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "orders"
        constraints = [
            models.CheckConstraint(
                check=Q(total_amount__gte=Decimal("0.00")),
                name="chk_order_total_non_negative",
            ),
            models.CheckConstraint(
                check=~Q(order_code=""),
                name="chk_order_code_non_empty",
            ),
            models.CheckConstraint(
                check=Q(status__in=["PENDING", "PAID", "CANCELLED"]),
                name="chk_order_status_valid",
            ),
        ]

    def clean(self):
        if self.order_code is not None:
            self.order_code = self.order_code.strip()
        super().clean()

    def save(self, *args, **kwargs):
        if self.order_code is not None:
            self.order_code = self.order_code.strip()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.order_code} - {self.status} (Rs. {self.total_amount})"


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
    )
    menu_item = models.ForeignKey(
        MenuItem,
        on_delete=models.PROTECT,
        related_name="order_items",
    )
    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
    )
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )

    class Meta:
        db_table = "order_items"
        constraints = [
            models.UniqueConstraint(
                fields=["order", "menu_item"],
                name="uq_order_menu_item",
            ),
            models.CheckConstraint(
                check=Q(quantity__gt=0),
                name="chk_order_item_qty_positive",
            ),
            models.CheckConstraint(
                check=Q(unit_price__gt=Decimal("0.00")),
                name="chk_order_item_unit_price_positive",
            ),
        ]

    def __str__(self):
        return f"{self.order.order_code}: {self.menu_item.name} x {self.quantity}"


class WalletTransaction(models.Model):
    class TxnType(models.TextChoices):
        RECHARGE = "RECHARGE", "Recharge"
        DEDUCT = "DEDUCT", "Deduct"

    wallet = models.ForeignKey(
        Wallet,
        on_delete=models.PROTECT,
        related_name="transactions",
    )
    order = models.ForeignKey(
        Order,
        on_delete=models.PROTECT,
        related_name="wallet_transactions",
        null=True,
        blank=True,
    )
    txn_type = models.CharField(
        max_length=20,
        choices=TxnType.choices,
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "wallet_transactions"
        constraints = [
            models.CheckConstraint(
                check=Q(amount__gt=Decimal("0.00")),
                name="chk_wallet_txn_amount_positive",
            ),
            models.CheckConstraint(
                check=Q(txn_type__in=["RECHARGE", "DEDUCT"]),
                name="chk_wallet_txn_type_valid",
            ),
            models.CheckConstraint(
                check=(
                    (Q(txn_type="RECHARGE") & Q(order__isnull=True))
                    | (Q(txn_type="DEDUCT") & Q(order__isnull=False))
                ),
                name="chk_wallet_txn_type_order",
            ),
        ]

    def clean(self):
        super().clean()
        if self.order_id and self.wallet_id and self.order.wallet_id != self.wallet_id:
            raise ValidationError("Transaction wallet must match the linked order's wallet.")

    def __str__(self):
        return f"{self.wallet.owner_name}: {self.txn_type} Rs. {self.amount}"


class AuditLog(models.Model):
    class Status(models.TextChoices):
        SUCCESS = "SUCCESS", "Success"
        FAILED = "FAILED", "Failed"

    order_code = models.CharField(max_length=40)
    wallet = models.ForeignKey(
        Wallet,
        on_delete=models.SET_NULL,
        related_name="audit_logs",
        null=True,
        blank=True,
    )
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
    )
    reason = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "audit_logs"
        constraints = [
            models.CheckConstraint(
                check=~Q(order_code=""),
                name="chk_audit_order_code_non_empty",
            ),
            models.CheckConstraint(
                check=Q(total_amount__gte=Decimal("0.00")),
                name="chk_audit_total_non_negative",
            ),
            models.CheckConstraint(
                check=Q(status__in=["SUCCESS", "FAILED"]),
                name="chk_audit_status_valid",
            ),
        ]

    def clean(self):
        if self.order_code is not None:
            self.order_code = self.order_code.strip()
        if self.reason is not None:
            self.reason = self.reason.strip()
        super().clean()

    def save(self, *args, **kwargs):
        if self.order_code is not None:
            self.order_code = self.order_code.strip()
        if self.reason is not None:
            self.reason = self.reason.strip()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.order_code} [{self.status}] - {self.reason}"


class TourPass(models.Model):
    class PassType(models.TextChoices):
        ENTRY = "ENTRY", "Entry"
        STAY = "STAY", "Stay"

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        CANCELLED = "CANCELLED", "Cancelled"
        EXPIRED = "EXPIRED", "Expired"

    pass_code = models.CharField(max_length=40, unique=True)
    guest_name = models.CharField(max_length=120)
    wallet = models.ForeignKey(
        Wallet,
        on_delete=models.PROTECT,
        related_name="tour_passes",
    )
    pass_type = models.CharField(
        max_length=20,
        choices=PassType.choices,
    )
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "tour_passes"
        constraints = [
            models.CheckConstraint(
                check=~Q(pass_code=""),
                name="chk_tour_pass_code_non_empty",
            ),
            models.CheckConstraint(
                check=~Q(guest_name=""),
                name="chk_tour_pass_guest_non_empty",
            ),
            models.CheckConstraint(
                check=Q(pass_type__in=["ENTRY", "STAY"]),
                name="chk_tour_pass_type_valid",
            ),
            models.CheckConstraint(
                check=Q(status__in=["ACTIVE", "CANCELLED", "EXPIRED"]),
                name="chk_tour_pass_status_valid",
            ),
            models.CheckConstraint(
                check=(
                    (Q(pass_type="ENTRY") & Q(end_date=F("start_date")))
                    | (Q(pass_type="STAY") & Q(end_date__gt=F("start_date")))
                ),
                name="chk_tour_pass_dates",
            ),
        ]

    def clean(self):
        if self.pass_code is not None:
            self.pass_code = self.pass_code.strip()
        if self.guest_name is not None:
            self.guest_name = self.guest_name.strip()
        super().clean()

    def save(self, *args, **kwargs):
        if self.pass_code is not None:
            self.pass_code = self.pass_code.strip()
        if self.guest_name is not None:
            self.guest_name = self.guest_name.strip()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.pass_code} ({self.pass_type}) - {self.guest_name} [{self.status}]"
