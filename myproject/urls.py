from django.contrib.auth.decorators import login_required
from django.contrib import admin
from django.urls import path
from myproject import views

from django.conf import settings
from django.conf.urls.static import static



urlpatterns = [
    path('', views.homepage, name='homepage'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('admin/', admin.site.urls),

    path("seller/register/", views.seller_register, name="seller_register"),
    path("seller/login/", views.seller_login, name="seller_login"),
    path("seller/manage-products/", views.manage_products, name="manage-products"),
    path('seller/manage-products/<str:category>/', views.manage_products, name='manage-products'),
    path("seller/profile/", views.seller_profile, name="seller_profile"),
    path('seller/home/', views.seller_homepage, name='seller_homepage'),
    path('seller/listings/', views.seller_product_list, name='seller_product_list'),

    path('seller/dashboard/', views.seller_dashboard, name='seller_dashboard'),
    path('seller/product/delete/<int:product_id>/', views.delete_product, name='delete_product'),
    path('seller/sales-history/', views.seller_sales_history, name='seller_sales_history'),

    path('product/edit/<int:product_id>/', views.edit_product, name='edit_product'),



    path("products/<str:category>/", views.product_list, name="category_products"),

    path("cart/", views.view_cart, name="view_cart"),
    path("cart/add/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/remove/<int:product_id>/", views.remove_from_cart, name="remove_from_cart"),
    path("cart/update/<int:product_id>/<str:action>/", views.update_quantity, name="update_quantity"),


    path('forgot-password/', views.forgot_password, name="forgot_password"),
    path('reset-password/', views.reset_password, name="reset_password"),


    path('buy/<int:product_id>/', views.buy_now, name='buy_now'),
    path('checkout/<int:order_id>/', views.checkout, name='checkout'),
    path("checkout/", views.checkout, name="checkout"),
    path("order-success/", views.order_success, name="order_success"),
    path("order-success/<int:order_id>/", views.order_success, name="order_success"),
    path("my-orders/", views.my_orders, name="my_orders"),
    path("product/<int:product_id>/", views.product_detail, name="product_detail"),
    

    path('profile/dashboard', views.profile_dashboard, name='profile_dashboard'),
    path('profile/orders', views.order_success, name='orders_success'),
    path('profile/security', views.profile_security, name='profile_security'),

    path('address/', views.profile_address, name='profile_address'), 
    path('profile/address/<int:address_id>/', views.profile_address, name='profile_address'),

    path('buy/<int:product_id>/', views.buy_now, name='buy_now'),
    path('buy/', views.buy_cart, name='buy_cart'),
    


    path('profile/payments', views.profile_payments, name='pofile_payments'),
    path('profile/details', views.order_details, name='order_details'),
    path('profile/change-picture/', views.change_profile_picture, name='change_profile_picture'),



    path('order/<int:order_id>/confirm/', views.confirm_order, name='confirm_order'),
    path('order/<int:order_id>/ship/', views.ship_order, name='ship_order'),
    path('order/<int:order_id>/deliver/', views.deliver_order, name='deliver_order'),
    path('order/<int:order_id>/cancel/', views.cancel_order, name='cancel_order'),
    path('order/<int:order_id>/tracking/', views.order_tracking, name='order_tracking'),
    path('order/<int:order_id>/success/', views.order_success, name='order_success'),

    # path('delivery/order/<int:order_id>/<str:new_status>/', views.update_delivery_status, name='update_delivery_status'),

    path('delivery/register/', views.delivery_register, name='delivery_register'),
    path('delivery/login/', views.delivery_login, name='delivery_login'),
    path('delivery/dashboard/', views.delivery_dashboard, name='delivery_dashboard'),
    # path('delivery/update-status/<int:order_id>/', views.update_delivery_status, name='update_delivery_status'),
    # path('update-status/<int:order_id>/<str:action>/', views.update_order_status, name='update_order_status'),
    # path('delivery/dashboard/', views.delivery_dashboard, name='delivery_dashboard'),
    path('delivery/update/<int:order_id>/<str:action>/', views.update_order_status, name='update_order_status'),



]



if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
