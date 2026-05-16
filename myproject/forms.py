from django import forms
from .models import User,Product,Address,DeliveryPartner
from django.contrib.auth.forms import UserCreationForm

from django.contrib.auth.forms import PasswordChangeForm
from .models import Profile # Assuming your custom Profile model is here


class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput) # for hide a  pass

    class Meta:
        model = User # for user model
        fields = ['username', 'email', 'password']


class SellerRegisterForm(UserCreationForm):
    class Meta:
        model = User    
        fields = ['username', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'seller'   # assign seller role automatically
        if commit:
            user.save()
        return user



class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'description', 'price', 'stock', 'image', 'category']


#user profile in login option

# 1. Form for editing Name and Email (User Model Fields)
class UserEditForm(forms.ModelForm):
    first_name = forms.CharField(label='First Name', max_length=30, required=False)
    last_name = forms.CharField(label='Last Name', max_length=150, required=False)
    email = forms.EmailField(label='Email Address', required=True)

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')

# 2. Form for changing the Profile Picture (Profile Model Field)
class ProfilePictureForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['profile_image']
# address 
class AddressForm(forms.ModelForm):
    # Optional: Customize fields for better display/validation
    full_name = forms.CharField(label='Full Name (First and Last name)', max_length=100)
    
    # Example for phone number validation (simple regex, more robust validation is often needed)
    phone_number = forms.CharField(
        label='Mobile Number', 
        max_length=20, 
        widget=forms.TextInput(attrs={'placeholder': 'e.g., 9876543210'})
    )

    class Meta:
        # Link the form to the Address model
        model = Address
        # Specify the fields the user is allowed to fill in
        # Note: 'user' and 'is_default' are usually handled in the view, 
        # not by the user directly via the form.
        fields = (
            'full_name', 
            'phone_number', 
            'street_address_1', 
            'street_address_2', 
            'city', 
            'state', 
            'zip_code', 
            'country'
        )

        # Optional: Add custom labels or help text
        labels = {
            'street_address_1': 'Street Address Line 1',
            'street_address_2': 'Street Address Line 2 (Optional)',
        }

class DeliveryRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    phone_number = forms.CharField(max_length=15)
    vehicle_number = forms.CharField(max_length=20)
    area_assigned = forms.CharField(max_length=100)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'delivery'
        if commit:
            user.save()
            DeliveryPartner.objects.create(
                user=user,
                phone_number=self.cleaned_data['phone_number'],
                vehicle_number=self.cleaned_data['vehicle_number'],
                area_assigned=self.cleaned_data['area_assigned']
            )
        return user