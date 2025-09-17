from django.urls import path
from .views import (
    ProductListView,
    OrderCreateView,
    UpdateOrderStatusView,
    ReviewCreateView,
    ReturnRequestCreateView,
)

urlpatterns = [
    path('products/', ProductListView.as_view(), name='product-list'),


    path('orders/', OrderCreateView.as_view(), name='order-create'),
    path('orders/<int:pk>/update-status/', UpdateOrderStatusView.as_view(), name='order-update-status'),


    path('reviews/', ReviewCreateView.as_view(), name='review-create'),

    path('returns/', ReturnRequestCreateView.as_view(), name='return-create'),
]
