from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User,
    Category,
    Product,
    ProductImage,
    Piece,
    Order,
    CartItem,
    PaymentCard,
    Review,
    ReturnRequest,
)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Informações adicionais", {"fields": ("cpf", "address", "role")}),
    )
    list_display = ("username", "email", "cpf", "role", "is_staff", "is_active")
    list_filter = ("role", "is_staff", "is_active")
    search_fields = ("username", "email", "cpf")



class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


class PieceInline(admin.TabularInline):
    model = Piece
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "installment_max", "avg_rating", "rating_count")
    list_filter = ("category",)
    search_fields = ("name", "description")
    inlines = [ProductImageInline, PieceInline]



@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)



class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 1


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "total", "discount", "payment_method", "status", "created_at")
    list_filter = ("status", "payment_method", "created_at")
    search_fields = ("id", "user__username", "tracking_code")
    inlines = [CartItemInline]


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ("order", "product", "quantity", "price")



@admin.register(PaymentCard)
class PaymentCardAdmin(admin.ModelAdmin):
    list_display = ("order", "holder_name", "number", "expiration")



@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("product", "user", "rating", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("product__name", "user__username")


@admin.register(ReturnRequest)
class ReturnRequestAdmin(admin.ModelAdmin):
    list_display = ("order", "item", "reason", "requested_at")
    search_fields = ("order__id", "item__product__name")
