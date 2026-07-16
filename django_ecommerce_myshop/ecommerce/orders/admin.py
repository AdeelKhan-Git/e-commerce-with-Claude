from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    raw_id_fields = ['product']
    extra = 0
    readonly_fields = ['product_name', 'price', 'quantity']
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'email', 'status', 'paid', 'total_cost', 'created_at')
    list_filter = ('status', 'paid', 'created_at')
    list_editable = ('status', 'paid')
    search_fields = ('full_name', 'email', 'id')
    inlines = [OrderItemInline]
    date_hierarchy = 'created_at'

    def total_cost(self, obj):
        return obj.get_total_cost()
    total_cost.short_description = 'Total'
