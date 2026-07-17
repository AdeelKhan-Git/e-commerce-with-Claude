from django.contrib import admin
from django.utils.html import format_html
from .models import Order, OrderItem, OrderStatusHistory


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    raw_id_fields = ['product']
    extra = 0
    readonly_fields = ['product_name', 'price', 'quantity']
    can_delete = False


class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    readonly_fields = ['status', 'note', 'created_at']
    can_delete = False
    ordering = ['created_at']

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'email', 'status', 'paid', 'total_cost', 'created_at')
    list_filter = ('status', 'paid', 'created_at')
    list_editable = ('status', 'paid')
    search_fields = ('full_name', 'email', 'id')
    readonly_fields = ('tracking_number', 'tracking_link', 'created_at', 'updated_at')
    fieldsets = (
        ('Customer', {'fields': ('user', 'full_name', 'email', 'phone')}),
        ('Shipping Address', {'fields': ('address', 'city', 'postal_code', 'country')}),
        ('Order Status', {'fields': ('status', 'paid')}),
        ('Tracking', {'fields': ('tracking_number', 'tracking_link')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )
    inlines = [OrderItemInline, OrderStatusHistoryInline]
    date_hierarchy = 'created_at'

    def total_cost(self, obj):
        return obj.get_total_cost()
    total_cost.short_description = 'Total'

    def tracking_link(self, obj):
        if not obj.pk:
            return '-'
        url = obj.get_tracking_url()
        return format_html('<a href="{}" target="_blank">{}</a>', url, url)
    tracking_link.short_description = 'Customer tracking link'
