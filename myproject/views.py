from django.shortcuts import render, redirect, get_object_or_404
from .forms import  ProductForm ,ProfilePictureForm, UserEditForm,AddressForm
from myproject.models import User, Product , Cart , Order ,Profile,Address,SellerProfile,DeliveryPartner, OrderItem 
from django.contrib import messages
from django.contrib.auth.decorators import login_required 
from django.contrib.auth import authenticate, login, logout
from django.core.exceptions import PermissionDenied
from django.contrib.auth.hashers import make_password
from django.contrib.auth.forms import PasswordChangeForm
from decimal import Decimal
from django.db.models import Count, Q , Sum, F




def homepage(request):
    username = None
    if 'user_id' in request.session:
        try:
            user = User.objects.get(id=request.session['user_id'])
            username = user.username
        except User.DoesNotExist:
            pass
    return render(request, "index.html", {'username': username})


def register_view(request):
    next_url = request.GET.get('next', 'homepage')  # preserve ?next=
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        next_url = request.POST.get('next', next_url)

        if password != confirm_password:
            messages.error(request, "Passwords do not match!")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists!")
            return redirect('register')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered!")
            return redirect('register')

        # ✅ Create as customer
        user = User.objects.create_user(username=username, email=email, password=password)
        user.role = "customer"
        user.save()

        login(request, user)
        messages.success(request, "Registration successful!")
        return redirect(next_url)

    return render(request, 'registration/register.html', {"next": next_url})



def login_view(request):
    next_url = request.GET.get('next', 'homepage')  # default redirect after login

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        next_url = request.POST.get('next', next_url)

        user = authenticate(request, username=username, password=password)

        if user is not None:
            if user.role == "customer":
                login(request, user)
                messages.success(request, f"Welcome back, {user.username}!")
                return redirect(next_url)
            else:
                messages.error(request, "Only customers can log in here.")
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, 'registration/login.html', {"next": next_url})



def logout_view(request):
    logout(request)
    return redirect('homepage')



def seller_register(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            messages.error(request, "Passwords do not match!")
            return redirect('seller_register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists!")
            return redirect('seller_register')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered!")
            return redirect('seller_register')

        # Create seller user (password is hashed automatically)
        user = User.objects.create_user(username=username, email=email, password=password)
        user.role = "seller"
        user.save()

        login(request, user)  # auto-login after registration
        messages.success(request, "Seller account created successfully!")
        return redirect('seller_homepage')

    return render(request, "seller/seller_register.html")


# Seller Login
def seller_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None and user.role == "seller":
            login(request, user)
            return redirect("seller_homepage")
        else:
            messages.error(request, "Invalid credentials or not a seller")

    return render(request, "seller/seller_login.html")


@login_required
def seller_profile(request):
    if request.user.role != "seller":
        raise PermissionDenied("You are not authorized to view this page.")

    seller = request.user
    products = Product.objects.filter(seller=seller)
    total_products = products.count()

    context = {
        "seller": seller,
        "products": products,
        "total_products": total_products,
    }
    return render(request, "seller/seller_profile.html", context)

def product_list(request, category=None):
    if category:
        products = Product.objects.filter(category__iexact=category)
        template = f"{category}.html"
    else:
        products = Product.objects.all()
        template = "products.html"

    return render(request, template, {
        "products": products,
        "category": category,
    })



@login_required
def manage_products(request, category=None):
    print("DEBUG:", request.user.username, request.user.role)

    if request.user.role != "seller":
        raise PermissionDenied

    # Get seller profile for logged-in user
    seller_profile = get_object_or_404(SellerProfile, user=request.user)

    form = ProductForm()

    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = seller_profile   # FIXED
            product.save()
            return redirect('seller_homepage')

    # Filter products by seller_profile, not user
    products = Product.objects.filter(seller=seller_profile)   # FIXED

    if category:
        products = products.filter(category__iexact=category)

    template_name = f"{category}.html" if category else "seller/manage_products.html"

    return render(request, template_name, {
        "form": form,
        "products": products,
    })

# ✅ Add product to cart
@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = Cart.objects.get_or_create(user=request.user, product=product)

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect('view_cart')

# ✅ View cart
@login_required
def view_cart(request):
    cart_items = Cart.objects.filter(user=request.user)
    total_price = sum(item.total_price() for item in cart_items)
    return render(request, "cart.html", {"cart_items": cart_items, "total_price": total_price})

# ✅ Remove item from cart
@login_required
def remove_from_cart(request, product_id):
    cart_item = get_object_or_404(Cart, user=request.user, product_id=product_id)
    cart_item.delete()
    return redirect('view_cart')

# ✅ Update quantity (increase / decrease)
@login_required
def update_quantity(request, product_id, action):
    cart_item = get_object_or_404(Cart, user=request.user, product_id=product_id)

    if action == "increase":
        cart_item.quantity += 1
        cart_item.save()
    elif action == "decrease":
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            cart_item.delete()

    return redirect('view_cart')


# P

def forgot_password(request):
    if request.method == "POST":
        email = request.POST.get("email")
        try:
            user = User.objects.get(email=email)
            request.session['reset_user'] = user.id
            messages.info(request, "Now set your new password.")
            return redirect("reset_password")
        except User.DoesNotExist:
            messages.error(request, "❌ No account found with this email.")
            return redirect("forgot_password")
    return render(request, "registration/forgot_password.html")

def reset_password(request):
    user_id = request.session.get("reset_user")
    if not user_id:
        messages.warning(request, "⚠️ Session expired. Please try again.")
        return redirect("forgot_password")

    if request.method == "POST":
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")

        if password1 != password2:
            messages.error(request, "Passwords do not match.")
            return redirect("reset_password")

        if len(password1) < 6:
            messages.warning(request, "⚠️ Password must be at least 6 characters long.")
            return redirect("reset_password")

        user = User.objects.get(id=user_id)
        user.password = make_password(password1)
        user.save()

        messages.success(request, "✅ Password updated successfully. Please login.")
        del request.session['reset_user']
        return redirect("login")

    return render(request, "registration/reset_password.html")



@login_required
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, "order/product_detail.html", {"product": product})

@login_required
def checkout(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    address = Address.objects.filter(user=request.user, is_default=True).first()

    if not address:
        address = Address.objects.filter(user=request.user).last()

    if request.method == "POST":
        # Get selected payment method (default COD)
        payment_method = request.POST.get("payment", "COD")

        # Update order
        order.payment_method = payment_method
        order.status = Order.STATUS_CONFIRMED
        order.save()

        messages.success(request, "Order placed successfully!")

        # ✅ Redirect to the Order Success page with order_id
        return redirect("order_success", order_id=order.id)

    # Display checkout page with details
    return render(request, "order/checkout.html", {
        "order": order,
        "address": address,
        "items_total": order.items_total,
        "delivery_charge": order.delivery_charge,
        "total_amount": order.total_amount,
        "user": request.user,
    })
@login_required
def cart_checkout(request):
    # Get all items from cart for the logged-in user
    cart_items = Cart.objects.filter(user=request.user)

    if not cart_items:
        messages.error(request, "Your cart is empty!")
        return redirect("cart")

    # Calculate totals
    items_total = sum(item.product.price * item.quantity for item in cart_items)
    delivery_charge = 40
    total_amount = items_total + delivery_charge

    address = Address.objects.filter(user=request.user, is_default=True).first()

    if request.method == "POST":
        payment_method = request.POST.get("payment", "COD")

        # Create FINAL order after checkout
        order = Order.objects.create(
            user=request.user,
            items_total=items_total,
            delivery_charge=delivery_charge,
            total_amount=total_amount,
            payment_method=payment_method,
            status=Order.STATUS_CONFIRMED,
        )

        # Add all cart items inside order (optional)
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price,
            )

            # reduce stock
            item.product.stock -= item.quantity
            item.product.save()

        # Clear cart
        cart_items.delete()

        return redirect("order_success", order_id=order.id)

    return render(request, "order/cart_checkout.html", {
        "cart_items": cart_items,
        "items_total": items_total,
        "delivery_charge": delivery_charge,
        "total_amount": total_amount,
        "address": address,
    })


@login_required
def order_success(request, order_id=None):
    if order_id:
        order = get_object_or_404(Order, id=order_id, user=request.user)
    else:
        order = Order.objects.filter(user=request.user).order_by('-created_at').first()

    if not order:
        messages.info(request, "You have no orders yet.")
        return redirect("homepage")

    return render(request, "order/order_success.html", {
        "order": order,
        "items": order.items.all(),
    })


# D

# =========================================================================
# User Profile Dashboard Views
# =========================================================================

@login_required
def profile_dashboard(request):
    context = {
        'user': request.user,
        'active_tab': 'dashboard'
    }
    return render(request, 'user_profile/dashboard.html', context)

@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, "order/my_orders.html", {"orders": orders})



@login_required
def profile_security(request):
    context = {
        'user': request.user,
        'active_tab': 'security'
    }
    return render(request, 'user_profile/dashboard.html', context)



@login_required
def profile_address(request, address_id=None):
    """
    Display all saved addresses, allow adding new ones,
    updating or deleting existing ones.
    """

    # 1️⃣ Fetch all addresses belonging to the logged-in user
    user_addresses = Address.objects.filter(user=request.user)
    editing_address = None

    # 2️⃣ Handle POST requests
    if request.method == 'POST':

        # --- Delete Address ---
        if 'delete_address' in request.POST:
            address_id_to_delete = request.POST.get('address_id_to_delete')
            if address_id_to_delete:
                try:
                    address_to_delete = get_object_or_404(Address, id=address_id_to_delete, user=request.user)
                    name = address_to_delete.full_name
                    address_to_delete.delete()
                    messages.success(request, f"Address for {name} deleted successfully! 🗑️")
                except Exception:
                    messages.error(request, "Error deleting address.")
            return redirect('profile_address')

        # --- Add or Update Address ---
        else:
            if address_id:
                editing_address = get_object_or_404(Address, id=address_id, user=request.user)
                form = AddressForm(request.POST, instance=editing_address)
            else:
                form = AddressForm(request.POST)

            if form.is_valid():
                address = form.save(commit=False)
                address.user = request.user

                # if set as default, unset others
                if address.is_default:
                    Address.objects.filter(user=request.user, is_default=True).update(is_default=False)

                address.save()
                action = "updated" if editing_address else "added"
                messages.success(request, f"Address for {address.full_name} {action} successfully! 🏠")
                return redirect('profile_address')
            else:
                messages.error(request, "Please correct the errors below.")

    else:
        # 3️⃣ Handle GET requests (Show form)
        if address_id:
            editing_address = get_object_or_404(Address, id=address_id, user=request.user)
            form = AddressForm(instance=editing_address)
        else:
            form = AddressForm()

    # 4️⃣ Render page
    context = {
        'addresses': user_addresses,
        'form': form,
        'editing_address': editing_address,
        'active_tab': 'addresses',
    }
    return render(request, 'user_profile/address.html', context)

def update_profile_address(user):
    """
    Sync user's default or latest address into their profile_address field.
    """
    address = Address.objects.filter(user=user, is_default=True).first()

    if not address:
        address = Address.objects.filter(user=user).last()

    if address:
        user.profile_address = (
            f"{address.full_name}, "
            f"{address.street_address_1}, "
            f"{address.city}, "
            f"{address.state} - {address.zip_code}, "
            f"{address.country}"
        )
        user.save(update_fields=['profile_address'])

@login_required
def profile_payments(request):
    payment_methods = []

    context = {
        'user': request.user,
        'payment_methods': payment_methods,
        'active_tab': 'payments'
    }
    return render(request, 'user_profile/dashboard.html', context)


@login_required
def order_details(request, order_id):
    order_data = {
        'id': order_id,
        'status': 'Delivered',
        'items': [{'name': 'Sample Product', 'price': 1000}],
        'shipping_address': 'User Address'
    }

    context = {
        'user': request.user,
        'order': order_data,
        'active_tab': 'orders'
    }

    return render(request, 'user_profile/order_details.html', context)


#seller homepage
@login_required
def seller_homepage(request):
    user = request.user

    # Check role
    if user.role != 'seller':
        return redirect('/')  # redirect non-sellers to home

    # Try to get existing profile, or create one if missing
    seller, created = SellerProfile.objects.get_or_create(user=user)

    # You can optionally set default values if created
    if created:
        seller.shop_name = f"{user.username}'s Shop"
        seller.save()

    context = {'seller': seller}
    return render(request, 'seller_homepage.html', context)

@login_required
def seller_product_list(request):

    if request.user.role != "seller":
        raise PermissionDenied

    # Get the seller profile for the logged-in user
    seller_profile = get_object_or_404(SellerProfile, user=request.user)

    # Filter products by SellerProfile (NOT User)
    seller_products = Product.objects.filter(seller=seller_profile).order_by('-id')

    context = {
        'products': seller_products,
    }
    return render(request, 'seller/seller_product_list.html', context)

@login_required
def seller_dashboard(request):
    """Show all products belonging to the logged-in seller."""

    if request.user.role != "seller":
        raise PermissionDenied

    # Get SellerProfile instance
    seller_profile = get_object_or_404(SellerProfile, user=request.user)

    # Filter products using SellerProfile
    products = Product.objects.filter(seller=seller_profile)

    return render(request, 'seller_homepage.html', {'products': products})


@login_required
def delete_product(request, product_id):

    if request.user.role != "seller":
        raise PermissionDenied

    seller_profile = get_object_or_404(SellerProfile, user=request.user)

    product = get_object_or_404(Product, id=product_id, seller=seller_profile)

    if request.method == 'POST':
        product.delete()
        messages.success(request, f"🗑 '{product.name}' deleted successfully!")
        return redirect('seller_dashboard')

    return render(request, 'seller_product_list.html', {'product': product})

@login_required
def edit_product(request, product_id):

    if request.user.role != "seller":
        raise PermissionDenied

    seller_profile = get_object_or_404(SellerProfile, user=request.user)

    product = get_object_or_404(Product, id=product_id, seller=seller_profile)

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f"✅ '{product.name}' updated successfully!")
            return redirect('seller_dashboard')
    else:
        form = ProductForm(instance=product)

    return render(request, 'seller/edit_product.html', {'form': form, 'product': product})

@login_required
def seller_sales_history(request):
    seller = get_object_or_404(SellerProfile, user=request.user)

    # All sold order items for this seller
    sold_items = OrderItem.objects.filter(
        product__seller=seller,
        order__status="Delivered"
    ).select_related('product', 'order')

    # Total summary for everything
    summary = sold_items.aggregate(
        total_sold=Count('id'),
        total_quantity=Sum('quantity'),
        total_revenue=Sum(F('price') * F('quantity'))
    )

    # ⭐ Per-product earning summary
    product_summary = (
        sold_items
        .values('product__id', 'product__name')
        .annotate(
            units_sold=Sum('quantity'),
            revenue=Sum(F('price') * F('quantity'))
        )
        .order_by('-revenue')
    )

    context = {
        "seller": seller,
        "sold_items": sold_items,
        "summary": summary,
        "product_summary": product_summary,
    }

    return render(request, "seller/sales_history.html", context)


#user profile login 

@login_required
def profile_security(request):
    # Ensure Profile object exists
    profile, created = Profile.objects.get_or_create(user=request.user)
    
    # Initialize all three forms with user data
    pic_form = ProfilePictureForm(instance=profile)
    user_form = UserEditForm(instance=request.user)
    password_form = PasswordChangeForm(user=request.user)

    if request.method == 'POST':
        # --- 1. Handle User Edit Form Submission ---
        if 'update_user' in request.POST:
            user_form = UserEditForm(request.POST, instance=request.user)
            if user_form.is_valid():
                user_form.save()
                messages.success(request, 'Your personal details have been updated successfully.')
                return redirect('profile_security')

        # --- 2. Handle Password Change Form Submission ---
        elif 'change_password' in request.POST:
            password_form = PasswordChangeForm(user=request.user, data=request.POST)
            if password_form.is_valid():
                password_form.save()
                # Important: Update the session to prevent the user being logged out
                from django.contrib.auth import update_session_auth_hash
                update_session_auth_hash(request, password_form.user)
                messages.success(request, 'Your password has been changed successfully.')
                return redirect('profile_security')
            else:
                messages.error(request, 'Error changing password. Please check your inputs.')

        # --- 3. Handle Profile Picture Form Submission (already handled by change_profile_picture view, 
        # but included the placeholder logic here for completeness if you merged them) ---
        # Note: We rely on the dedicated 'change_profile_picture' view for this.
        
        # Reloading forms in case of an error in the password change block
        pic_form = ProfilePictureForm(instance=profile)
        
    context = {
        'user': request.user,
        'active_tab': 'security',
        'pic_form': pic_form, # For profile image
        'user_form': user_form, # For name/email edit
        'password_form': password_form, # For password change
    }
    return render(request, 'user_profile/dashboard.html', context)

# Keep the image view separate for clean URL handling
@login_required
def change_profile_picture(request):
    # ... (Your existing implementation for image upload remains here)
    profile = Profile.objects.get_or_create(user=request.user)[0]
    if request.method == 'POST':
        form = ProfilePictureForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile picture updated successfully.')
            return redirect('profile_security') 
    return redirect('profile_security')


@login_required
def checkout(request, order_id):
    # Get the order by ID
    order = get_object_or_404(Order, id=order_id, user=request.user)

    # Get default or latest address
    address = Address.objects.filter(user=request.user, is_default=True).first()

    if not address:
        address = Address.objects.filter(user=request.user).last()

    # If user submits updated address or payment
    if request.method == "POST":
        payment_method = request.POST.get("payment", "COD")

        # Update order details
        order.payment_method = payment_method
        order.status = Order.STATUS_CONFIRMED
        order.save()

        messages.success(request, "Your order has been confirmed successfully!")
        return redirect("homepage")

    # Calculate totals (if not already)
    items_total = order.price * order.quantity
    delivery_charge = order.delivery_charge
    total_amount = order.total_amount

    return render(request, "order/checkout.html", {
        "order": order,
        "address": address,
        "items_total": items_total,
        "delivery_charge": delivery_charge,
        "total_amount": total_amount,
        "user": request.user,
    })  

@login_required
def buy_now(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    address = Address.objects.filter(user=request.user, is_default=True).first()

    if request.method == 'POST':

        full_name = request.POST.get('full_name')
        phone_number = request.POST.get('phone_number')
        street_address_1 = request.POST.get('street_address_1')
        street_address_2 = request.POST.get('street_address_2')
        city = request.POST.get('city')
        state = request.POST.get('state')
        zip_code = request.POST.get('zip_code')
        country = request.POST.get('country', 'India')
        is_default = request.POST.get('is_default') == 'on'

        # SAVE/UPDATE ADDRESS
        if not address:
            address = Address.objects.create(
                user=request.user,
                full_name=full_name,
                phone_number=phone_number,
                street_address_1=street_address_1,
                street_address_2=street_address_2,
                city=city,
                state=state,
                zip_code=zip_code,
                country=country,
                is_default=is_default
            )
        else:
            address.full_name = full_name
            address.phone_number = phone_number
            address.street_address_1 = street_address_1
            address.street_address_2 = street_address_2
            address.city = city
            address.state = state
            address.zip_code = zip_code
            address.country = country
            address.is_default = is_default
            address.save()

        # CREATE ORDER (Single product)
        order = Order.objects.create(
            user=request.user,
            product=product,
            quantity=1,
            price=product.price,
            items_total=product.price,
            delivery_charge=40,
            total_amount=product.price + 40,
            address=f"{address.full_name}, {address.street_address_1}, {city}, {state} - {zip_code}",
            payment_method="COD",
            status=Order.STATUS_PENDING
        )

        # 🔥 REDUCE STOCK
        product.stock -= 1
        product.save()

        messages.success(request, "Order placed successfully!")
        # return redirect("order_success", order_id=order.id)
        return redirect("checkout", order_id=order.id)

    return render(request, "buy_now.html", {"product": product, "address": address})

@login_required
def buy_cart(request):
    cart_items = Cart.objects.filter(user=request.user)

    if not cart_items.exists():
        messages.error(request, "Your cart is empty!")
        return redirect("homepage")

    # Get default or latest address
    address = Address.objects.filter(user=request.user, is_default=True).first()
    if not address:
        address = Address.objects.filter(user=request.user).last()

    # GET → Show page
    if request.method != "POST":
        subtotal = sum(item.product.price * item.quantity for item in cart_items)
        delivery_charge = 40
        total_amount = subtotal + delivery_charge

        return render(request, "buy_cart.html", {
            "cart_items": cart_items,
            "address": address,
            "subtotal": subtotal,
            "delivery_charge": delivery_charge,
            "total_amount": total_amount,
        })

    # POST → Save address & create order
    full_name = request.POST.get('full_name')
    phone_number = request.POST.get('phone_number')
    street_address_1 = request.POST.get('street_address_1')
    street_address_2 = request.POST.get('street_address_2')
    city = request.POST.get('city')
    state = request.POST.get('state')
    zip_code = request.POST.get('zip_code')
    country = request.POST.get('country', 'India')
    is_default = request.POST.get('is_default') == 'on'

    # SAVE / UPDATE ADDRESS
    if not address:
        address = Address.objects.create(
            user=request.user,
            full_name=full_name,
            phone_number=phone_number,
            street_address_1=street_address_1,
            street_address_2=street_address_2,
            city=city,
            state=state,
            zip_code=zip_code,
            country=country,
            is_default=is_default
        )
    else:
        address.full_name = full_name
        address.phone_number = phone_number
        address.street_address_1 = street_address_1
        address.street_address_2 = street_address_2
        address.city = city
        address.state = state
        address.zip_code = zip_code
        address.country = country
        address.is_default = is_default
        address.save()

    # Create order
    order = Order.objects.create(
        user=request.user,
        price=0,
        delivery_charge=40,
        payment_method="COD",
        status=Order.STATUS_PENDING,
        address=f"{address.full_name}, {address.street_address_1}, {address.city}, {address.state} - {address.zip_code}",
    )

    subtotal = 0
    for item in cart_items:
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=item.product.price
        )

        subtotal += item.product.price * item.quantity

        # reduce stock
        item.product.stock -= item.quantity
        item.product.save()

    order.items_total = subtotal
    order.total_amount = subtotal + order.delivery_charge
    order.save()

    cart_items.delete()

    # return redirect("order_success", order_id=order.id)
    return redirect("checkout", order_id=order.id)
# delivery partner

@login_required
def confirm_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order.status = Order.STATUS_CONFIRMED
    order.save()
    messages.success(request, f"Order {order.id} confirmed!")
    return redirect('order_details', order_id=order.id)

@login_required
def ship_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order.status = Order.STATUS_SHIPPED
    order.save()
    messages.success(request, f"Order {order.id} shipped!")
    return redirect('order_tracking', order_id=order.id)


@login_required
def deliver_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order.status = Order.STATUS_DELIVERED
    order.save()
    messages.success(request, f"Order {order.id} delivered successfully!")
    return redirect('deliver_order', order_id=order.id)

@login_required
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order.status = Order.STATUS_CANCELLED
    order.save()
    messages.info(request, f"Order {order.id} cancelled.")
    return redirect('order_details', order_id=order.id)

@login_required
def order_tracking(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'order_tracking.html', {'order': order})


def delivery_register(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        phone = request.POST['phone']
        area = request.POST['area']
        vehicle = request.POST['vehicle']

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists!")
            return redirect('delivery_register')

        # Create user with role = 'delivery'
        user = User.objects.create_user(username=username, password=password, role='delivery')

        # Create delivery partner profile
        DeliveryPartner.objects.create(
            user=user,
            phone_number=phone,
            area_assigned=area,
            vehicle_number=vehicle
        )

        messages.success(request, "Registration successful! Please log in.")
        return redirect('delivery_login')

    return render(request, 'delivery/register.html')


# ---------- Delivery Login ----------
def delivery_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(username=username, password=password)
        if user is not None and user.role == 'delivery':
            login(request, user)
            return redirect('delivery_dashboard')
        else:
            messages.error(request, "Invalid credentials or not a delivery partner!")

    return render(request, 'delivery/login.html')

@login_required
def delivery_dashboard(request):
    # Get delivery partner object for logged-in user
    delivery_partner = get_object_or_404(DeliveryPartner, user=request.user)

    # Fetch orders assigned to this delivery partner
    assigned_orders = Order.objects.filter(delivery_partner=delivery_partner).order_by('-created_at')

    return render(request, 'delivery/dashboard.html', {
        'orders': assigned_orders,
        'delivery_partner': delivery_partner,
    })


@login_required
def update_order_status(request, order_id, action):
    order = get_object_or_404(Order, id=order_id)

    if action == "accept":
        order.status = "Confirmed"

    elif action == "reject":
        order.status = "Rejected"
        order.delivery_partner = None  # Optional: unassign

    elif action == "delivered":
        order.status = "Delivered"

    order.save()
    return redirect('delivery_dashboard')
@login_required
def delivery_dashboard(request):
    partner = get_object_or_404(DeliveryPartner, user=request.user)

    # All assigned orders
    orders = Order.objects.filter(delivery_partner=partner).order_by('-id')

    # Summary
    summary = orders.aggregate(
        total_orders=Count('id'),
        accepted=Count('id', filter=Q(status__in=["Confirmed", "Delivered"])),
        delivered=Count('id', filter=Q(status="Delivered")),
        rejected=Count('id', filter=Q(status="Rejected")),
    )
    summary["earnings"] = summary["delivered"] * 40

    context = {
        "delivery_partner": partner,
        "orders": orders,
        "summary": summary,
    }

    return render(request, "delivery/dashboard.html", context)