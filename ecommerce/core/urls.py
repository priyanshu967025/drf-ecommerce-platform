from django.urls import path
from .views import (
    UserList, UserDetail, ProductList, ProductDetail, CartDetail, OrderList, OrderDetail,
    RegisterView, LogoutView, CurrentUserView, SendOTPView, VerifyOTPView, ContactMessageView, OrderCheckoutView
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('register/send-otp/', SendOTPView.as_view(), name='send-otp'),
    path('register/verify-otp/', VerifyOTPView.as_view(), name='verify-otp'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('me/', CurrentUserView.as_view(), name='current-user'),
    path('users/', UserList.as_view(), name='user-list'),
    path('users/<int:pk>/', UserDetail.as_view(), name='user-detail'),
    path('products/', ProductList.as_view(), name='product-list'),
    path('products/<int:pk>/', ProductDetail.as_view(), name='product-detail'),
    path('cart/', CartDetail.as_view(), name='cart-detail'),
    path('orders/', OrderList.as_view(), name='order-list'),
    path('orders/checkout/', OrderCheckoutView.as_view(), name='order-checkout'),
    path('orders/<int:pk>/', OrderDetail.as_view(), name='order-detail'),
    path('contact/', ContactMessageView.as_view(), name='contact-message'),
]
