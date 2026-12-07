from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .models import Product, Order, OrderItem


def home(request):

    products = Product.objects.all()

    return render(
        request,
        "product/home.html",
        {
            "products": products
        }
    )



def product_detail(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id
    )

    return render(
        request,
        "product/product_detail.html",
        {
            "product": product
        }
    )



def add_to_cart(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id
    )

    # Get existing cart from session
    cart = request.session.get("cart", {})

    # Session keys are stored as strings
    product_id = str(product_id)

    # Increase quantity if product already exists
    if product_id in cart:

        cart[product_id] += 1

    else:

        cart[product_id] = 1

    # Save cart
    request.session["cart"] = cart
    request.session.modified = True

    return redirect("cart")

 

def cart(request):

    # Get cart from session
    cart = request.session.get("cart", {})

    cart_items = []

    total = 0


    # Build cart items
    for product_id, quantity in cart.items():

        product = get_object_or_404(
            Product,
            id=product_id
        )

        # Calculate subtotal
        subtotal = product.price * quantity

        # Add product information
        cart_items.append(
            {
                "product": product,
                "quantity": quantity,
                "subtotal": subtotal,
            }
        )

        # Add subtotal to total
        total += subtotal


    return render(
        request,
        "product/cart.html",
        {
            "cart_items": cart_items,
            "total": total,
        }
    )



def increase_quantity(request, product_id):

    cart = request.session.get("cart", {})

    product_id = str(product_id)


    if product_id in cart:

        cart[product_id] += 1


    request.session["cart"] = cart
    request.session.modified = True

    return redirect("cart")



def decrease_quantity(request, product_id):

    cart = request.session.get("cart", {})

    product_id = str(product_id)


    if product_id in cart:

        cart[product_id] -= 1


        # Remove product when quantity reaches zero
        if cart[product_id] <= 0:

            del cart[product_id]


    request.session["cart"] = cart
    request.session.modified = True

    return redirect("cart")



def remove_from_cart(request, product_id):

    cart = request.session.get("cart", {})

    product_id = str(product_id)


    if product_id in cart:

        del cart[product_id]


    request.session["cart"] = cart
    request.session.modified = True

    return redirect("cart")



def register(request):

    if request.method == "POST":

        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        password2 = request.POST.get("password2")


        # Check passwords
        if password != password2:

            return render(
                request,
                "product/register.html",
                {
                    "error": "Passwords do not match."
                }
            )


        # Check username
        if User.objects.filter(
            username=username
        ).exists():

            return render(
                request,
                "product/register.html",
                {
                    "error": "Username already exists."
                }
            )


        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )


        # Login immediately
        login(
            request,
            user
        )


        return redirect("home")


    return render(
        request,
        "product/register.html"
    )



def user_login(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")


        user = authenticate(
            request,
            username=username,
            password=password
        )


        if user is not None:

            login(
                request,
                user
            )

            return redirect("home")


        return render(
            request,
            "product/login.html",
            {
                "error": "Invalid username or password."
            }
        )


    return render(
        request,
        "product/login.html"
    )




def user_logout(request):

    logout(request)

    return redirect("home")




def checkout(request):

    cart = request.session.get("cart", {})

    if not cart:
        return redirect("cart")

    if request.method == "POST":

        if not request.user.is_authenticated:
            return redirect("user_login")

        order = Order.objects.create(
            user=request.user,
            first_name=request.POST.get("first_name"),
            last_name=request.POST.get("last_name"),
            email=request.POST.get("email"),
            address=request.POST.get("address"),
            city=request.POST.get("city"),
            postal_code=request.POST.get("postal_code"),
            total_price=0,
        )

        total = 0

        for product_id, quantity in cart.items():

            product = get_object_or_404(
                Product,
                id=product_id
            )

            total += product.price * quantity

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=product.price,
            )

        order.total_price = total
        order.save()

        request.session["cart"] = {}
        request.session.modified = True

        return redirect(
            "order_success",
            order_id=order.id
        )

    return render(
        request,
        "product/checkout.html",
        {
            "cart": cart
        }
    )
    cart = request.session.get("cart", {})

    if not cart:
        return redirect("cart")

    if request.method == "POST":

        if not request.user.is_authenticated:
            return redirect("user_login")

        order = order.objects.create(
            user=request.user,
            first_name=request.POST.get("first_name"),
            last_name=request.POST.get("last_name"),
            email=request.POST.get("email"),
            address=request.POST.get("address"),
            city=request.POST.get("city"),
            postal_code=request.POST.get("postal_code"),
            total_price=0,
        )

        total = 0

        for product_id, quantity in cart.items():

            product = get_object_or_404(Product, id=product_id)

            total += product.price * quantity

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=product.price,
            )

        order.total_price = total
        order.save()

        request.session["cart"] = {}
        request.session.modified = True

        return redirect("order_success", order_id=order.id)

    return render(
        request,
        "product/checkout.html",
        {"cart": cart}
    )

def order_success(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id
    )

    return render(
        request,
        "product/order_success.html",
        {
            "order": order
        }
    )

@login_required
def my_orders(request):

    orders = Order.objects.filter(
        user=request.user
    ).order_by("-created_at")

    return render(
        request,
        "product/my_orders.html",
        {
            "orders": orders
        }
    )


@login_required
def order_detail(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    order_items = OrderItem.objects.filter(
        order=order
    )
    order_items = order.items.all()

    return render(
        request,
        "product/order_detail.html",
        {
            "order": order,
            "order_items": order_items
        }
    )