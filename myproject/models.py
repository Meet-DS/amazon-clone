from django.db import models
from django import forms
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class User(AbstractUser):
    ROLE_CHOICES = (
        ('customer', 'Customer'),
        ('seller', 'Seller'),
        ('admin', 'Admin'),
        ('delivery', 'Delivery'),
    )
    username = models.CharField(max_length=100, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='customer')
    profile_address = models.TextField(blank=True, null=True)


    def __str__(self):
        return f"{self.username} ({self.role})"

class SellerProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    shop_name = models.CharField(max_length=200)
    shop_description = models.TextField(blank=True, null=True)
    profile_image = models.ImageField(upload_to='seller_profiles/', default='default_seller.png')
    rating = models.FloatField(default=0.0)
    total_sales = models.IntegerField(default=0)

    def __str__(self):
        return self.shop_name
    


class Product(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='products/', blank=True, null=True) # pillow version
    category = models.CharField(max_length=50, default="general")
    stock = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    seller = models.ForeignKey(User, on_delete=models.CASCADE) 
    created_at = models.DateTimeField(auto_now_add=True)
    seller = models.ForeignKey(SellerProfile, on_delete=models.CASCADE)



    def __str__(self):
        return self.name

class Cart(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    category = models.CharField(max_length=100, blank=True, null=True)  # auto-filled
    quantity = models.PositiveIntegerField(default=1)

    def save(self, *args, **kwargs):
        # auto-fill category from product if not set
        if self.product and not self.category:
            self.category = self.product.category
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.product.name} - {self.quantity}"

    def total_price(self):
        return self.product.price * self.quantity



class Order(models.Model):
    STATUS_PENDING = "Pending"
    STATUS_CONFIRMED = "Confirmed"
    STATUS_DELIVERED = "Delivered"
    STATUS_REJECTED = "Rejected"

    STATUS_CHOICES = (
        (STATUS_PENDING, "Pending"),
        (STATUS_CONFIRMED, "Confirmed"),
        (STATUS_DELIVERED, "Delivered"),
        (STATUS_REJECTED, "Rejected"), 
)

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    product = models.ForeignKey('Product', on_delete=models.SET_NULL, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    items_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    delivery_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    address = models.TextField(null=True, blank=True)
    payment_method = models.CharField(max_length=50, default="COD")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    delivery_partner = models.ForeignKey('DeliveryPartner', on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"Order #{self.id} - {self.product.name if self.product else 'No Product'} ({self.status})"
    
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey('Product', on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)  # price per item

    def subtotal(self):
        return self.quantity * self.price

#seller homepage


#user profile imge

class Profile(models.Model):
    # This is the critical line that links the Profile to the User
    user = models.OneToOneField(User, on_delete=models.CASCADE) 
    
    # Field to hold the profile image
    profile_image = models.ImageField(
        default='profile_pics/default.png', # Use a default image path
        upload_to='profile_pics'
    )
    # ... any other fields you want to add ...

    def __str__(self):
        return f'{self.user.username} Profile'

# user address 
class Address(models.Model):
    # Links the address to the User model (a user can have many addresses)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses')
    
    # Recipient details
    full_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20)
    
    # Address Lines
    street_address_1 = models.CharField(max_length=255)
    street_address_2 = models.CharField(max_length=255, blank=True, null=True) # Optional field
    
    # Location details
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    zip_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100, default='India') # Or your default country

    # Flag for setting the default shipping/billing address
    is_default = models.BooleanField(default=False) 

    def __str__(self):
        return f"{self.full_name} - {self.city}, {self.state}"
    
    class Meta:
        ordering = ['-is_default', 'id']

class DeliveryPartner(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15)
    area_assigned = models.CharField(max_length=100, null=True, blank=True)
    vehicle_number = models.CharField(max_length=20, null=True, blank=True)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return f"DeliveryPartner: {self.user.username}"
