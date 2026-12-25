from django.contrib import admin
from .models import (
    AuditLog,
    MenuItem,
    Order,
    OrderItem,
    TourPass,
    Wallet,
    WalletTransaction,
)


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ("id", "owner_name", "balance", "created_at")
    search_fields = ("owner_name",)
    readonly_fields = ("created_at",)


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "price", "stock", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name",)
    readonly_fields = ("created_at",)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "order_code", "wallet", "total_amount", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("order_code", "wallet__owner_name")
    readonly_fields = ("created_at",)
    inlines = [OrderItemInline]


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("id", "order", "menu_item", "quantity", "unit_price")
    search_fields = ("order__order_code", "menu_item__name")


@admin.register(WalletTransaction)
class WalletTransactionAdmin(admin.ModelAdmin):
    list_display = ("id", "wallet", "order", "txn_type", "amount", "created_at")
    list_filter = ("txn_type",)
    search_fields = ("wallet__owner_name", "order__order_code")
    readonly_fields = ("created_at",)


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("id", "order_code", "wallet", "total_amount", "status", "reason", "created_at")
    list_filter = ("status",)
    search_fields = ("order_code", "reason")
    readonly_fields = ("order_code", "wallet", "total_amount", "status", "reason", "created_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(TourPass)
class TourPassAdmin(admin.ModelAdmin):
    list_display = ("id", "pass_code", "guest_name", "wallet", "pass_type", "start_date", "end_date", "status")
    list_filter = ("pass_type", "status")
    search_fields = ("pass_code", "guest_name", "wallet__owner_name")
    readonly_fields = ("created_at",)
