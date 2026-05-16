from django.contrib import admin
from .models import User , Product , Cart , Address , SellerProfile , DeliveryPartner , Order


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'username', 'email', 'password')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'product', 'status', 'delivery_partner']
    list_filter = ['status']
    search_fields = ['user__username', 'product__name']

@admin.register(DeliveryPartner)
class DeliveryPartnerAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone_number', 'vehicle_number', 'area_assigned']


admin.site.register(Product)
admin.site.register(Cart)
admin.site.register(Address)
admin.site.register(SellerProfile)
