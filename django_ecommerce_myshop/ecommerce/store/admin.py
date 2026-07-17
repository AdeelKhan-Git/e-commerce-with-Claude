from django.contrib import admin
from django.utils.html import format_html
from django.utils.text import slugify
from .models import Category, Product, ProductImage, Review


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'is_active', 'product_count', 'thumb')
    list_filter = ('is_active',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

    def product_count(self, obj):
        return obj.products.count()
    product_count.short_description = 'Products'

    def thumb(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:40px;border-radius:4px;" />', obj.image.url)
        return '-'
    thumb.short_description = 'Image'


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'thumb', 'name', 'category', 'price', 'discount_price',
        'stock', 'available', 'featured', 'created_at',
    )
    list_display_links = ('name',)
    list_editable = ('price', 'discount_price', 'stock', 'available', 'featured')
    list_filter = ('available', 'featured', 'category', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    list_per_page = 25
    inlines = [ProductImageInline]
    fieldsets = (
        ('Basic information', {
            'fields': ('name', 'slug', 'category', 'description')
        }),
        ('Pricing & stock', {
            'fields': ('price', 'discount_price', 'stock')
        }),
        ('Media', {
            'fields': ('image',)
        }),
        ('Visibility', {
            'fields': ('available', 'featured')
        }),
    )

    def thumb(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:45px;width:45px;object-fit:cover;border-radius:6px;" />', obj.image.url)
        return '-'
    thumb.short_description = ''

    def save_model(self, request, obj, form, change):
        if not obj.slug:
            obj.slug = slugify(obj.name)
        super().save_model(request, obj, form, change)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('product__name', 'user__username')


admin.site.site_header = "AURELLE Administration"
admin.site.site_title = "AURELLE Admin"
admin.site.index_title = "Store Management Dashboard"
