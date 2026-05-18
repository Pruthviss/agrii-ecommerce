from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import login, authenticate, get_user_model
from django.http import JsonResponse
from django.core.paginator import Paginator
from .models import Product, FarmerProfile, Category, Order
from .forms import UserRegistrationForm, ProductForm

User = get_user_model()


def home(request):
    products = Product.objects.filter(is_available=True).select_related('farmer__user')
    categories = ['Vegetables', 'Fruits', 'Grains', 'Dairy']
    q = request.GET.get('q', '').strip()
    category_slug = request.GET.get('category', '').strip()
    sort = request.GET.get('sort', 'newest').strip()

    if q:
        products = products.filter(name__icontains=q)
    if category_slug:
        products = products.filter(category=category_slug)

    sort_map = {
        'price_asc': 'price',
        'price_desc': '-price',
        'name': 'name',
        'newest': '-created_at',
    }
    products = products.order_by(sort_map.get(sort, '-created_at'))

    paginator = Paginator(products, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    page_range = paginator.get_elided_page_range(number=page_obj.number, on_each_side=1, on_ends=1)

    query_params = request.GET.copy()
    if 'page' in query_params:
        query_params.pop('page')

    return render(
        request,
        'store/home.html',
        {
            'products': page_obj.object_list,
            'page_obj': page_obj,
            'categories': categories,
            'q': q,
            'selected_category': category_slug,
            'selected_sort': sort,
            'query_string': query_params.urlencode(),
            'page_range': page_range,
        },
    )


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    return render(request, 'store/product_detail.html', {'product': product})


def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            is_farmer = form.cleaned_data.get('is_farmer')
            if is_farmer:
                FarmerProfile.objects.create(user=user)
            login(request, user)
            messages.success(request, 'Registration successful.')
            return redirect('store:home')
    else:
        form = UserRegistrationForm()
    return render(request, 'registration/register.html', {'form': form})


def login_view(request):
    context = {
        'selected_role': 'Farmer',
        'email_value': '',
        'errors': {},
    }

    if request.method == 'POST':
        identifier = (request.POST.get('email') or request.POST.get('username') or '').strip()
        password = request.POST.get('password', '')
        selected_role = request.POST.get('role') or 'Buyer'

        context['selected_role'] = selected_role if selected_role in ('Farmer', 'Buyer') else 'Farmer'
        context['email_value'] = identifier

        errors = {}
        if not identifier:
            errors['email'] = 'Email or username is required.'
        if not password:
            errors['password'] = 'Password is required.'

        resolved_username = identifier
        if '@' in identifier:
            user_by_email = User.objects.filter(email__iexact=identifier).first()
            if user_by_email:
                resolved_username = user_by_email.get_username()

        user = None
        if not errors:
            user = authenticate(request, username=resolved_username, password=password)
            if not user:
                errors['general'] = 'Invalid credentials. Please check your email/username and password.'

        if user and not errors:
            if context['selected_role'] == 'Farmer' and not hasattr(user, 'farmer_profile'):
                errors['general'] = 'This account is not registered as a farmer. Choose Buyer instead.'

        if errors:
            context['errors'] = errors
            return render(request, 'registration/login.html', context)

        login(request, user)
        if context['selected_role'] == 'Farmer':
            return redirect('store:farmer_dashboard')
        return redirect('store:buyer_dashboard')

    return render(request, 'registration/login.html', context)


@login_required
def dashboard_redirect(request):
    if hasattr(request.user, 'farmer_profile'):
        return redirect('store:farmer_dashboard')
    return redirect('store:buyer_dashboard')


@login_required
def buyer_dashboard(request):
    cart = _get_or_create_cart(request)
    recent_orders = request.user.orders.all().order_by('-created_at')[:5]
    can_switch_to_farmer = hasattr(request.user, 'farmer_profile')
    return render(
        request,
        'store/buyer/dashboard.html',
        {
            'recent_orders': recent_orders,
            'cart': cart,
            'can_switch_to_farmer': can_switch_to_farmer,
        },
    )


@login_required
def farmer_dashboard(request):
    try:
        profile = request.user.farmer_profile
    except FarmerProfile.DoesNotExist:
        messages.error(request, 'You are not registered as a farmer.')
        return redirect('store:home')
    products = profile.products.all()
    return render(
        request,
        'store/farmer/dashboard.html',
        {
            'profile': profile,
            'products': products,
            'can_switch_to_buyer': True,
        },
    )


@login_required
def farmer_product_list(request):
    try:
        profile = request.user.farmer_profile
    except FarmerProfile.DoesNotExist:
        messages.error(request, 'You are not registered as a farmer.')
        return redirect('store:home')
    products = profile.products.all()
    return render(request, 'store/farmer/product_list.html', {'products': products})


@login_required
def farmer_product_create(request):
    try:
        profile = request.user.farmer_profile
    except FarmerProfile.DoesNotExist:
        messages.error(request, 'You are not registered as a farmer.')
        return redirect('store:home')

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.farmer = profile
            product.save()
            messages.success(request, 'Product created.')
            return redirect('store:farmer_product_list')
    else:
        form = ProductForm()
    return render(request, 'store/farmer/product_form.html', {'form': form})


@login_required
def farmer_product_edit(request, pk):
    try:
        profile = request.user.farmer_profile
    except FarmerProfile.DoesNotExist:
        messages.error(request, 'You are not registered as a farmer.')
        return redirect('store:home')

    product = get_object_or_404(Product, pk=pk, farmer=profile)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated.')
            return redirect('store:farmer_product_list')
    else:
        form = ProductForm(instance=product)
    return render(request, 'store/farmer/product_form.html', {'form': form, 'product': product})


@login_required
def farmer_product_delete(request, pk):
    try:
        profile = request.user.farmer_profile
    except FarmerProfile.DoesNotExist:
        messages.error(request, 'You are not registered as a farmer.')
        return redirect('store:home')

    product = get_object_or_404(Product, pk=pk, farmer=profile)
    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted.')
        return redirect('store:farmer_product_list')
    return render(request, 'store/farmer/confirm_delete.html', {'product': product})


def _get_or_create_cart(request):
    from .models import Cart
    cart = None
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
        if not cart:
            cart = Cart.objects.create(user=request.user)
            request.session['cart_id'] = cart.id
        return cart

    cart_id = request.session.get('cart_id')
    if cart_id:
        try:
            cart = Cart.objects.get(pk=cart_id)
        except Cart.DoesNotExist:
            cart = None
    if not cart:
        cart = Cart.objects.create()
        request.session['cart_id'] = cart.id
    return cart


def add_to_cart(request):
    from .models import Product, CartItem

    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=400)

    # Block farmers from adding to cart
    if request.user.is_authenticated and hasattr(request.user, 'farmer_profile'):
        return JsonResponse({'error': 'Farmers cannot add to cart'}, status=403)

    product_id = request.POST.get('product_id')
    try:
        quantity = int(request.POST.get('quantity', 1))
    except (TypeError, ValueError):
        return JsonResponse({'error': 'Invalid quantity'}, status=400)
    if quantity < 1:
        return JsonResponse({'error': 'Quantity must be at least 1'}, status=400)
    product = get_object_or_404(Product, pk=product_id, is_available=True)

    cart = _get_or_create_cart(request)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        item.quantity = item.quantity + quantity
    else:
        item.quantity = quantity
    item.save()

    return JsonResponse({
        'ok': True,
        'cart_count': sum(i.quantity for i in cart.items.all()),
        'item_id': item.id,
        'item_quantity': item.quantity,
    })


def update_cart_item(request, item_id):
    from .models import CartItem

    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=400)

    cart = _get_or_create_cart(request)
    item = get_object_or_404(CartItem, pk=item_id, cart=cart)
    try:
        quantity = int(request.POST.get('quantity', 1))
    except (TypeError, ValueError):
        return JsonResponse({'error': 'Invalid quantity'}, status=400)

    if quantity < 1:
        item.delete()
        return JsonResponse({
            'ok': True,
            'removed': True,
            'cart_count': sum(i.quantity for i in cart.items.all()),
            'cart_total': f"{cart.total_price():.2f}",
        })

    item.quantity = quantity
    item.save()
    return JsonResponse({
        'ok': True,
        'removed': False,
        'cart_count': sum(i.quantity for i in cart.items.all()),
        'cart_total': f"{cart.total_price():.2f}",
        'item_subtotal': f"{item.subtotal():.2f}",
    })


def remove_cart_item(request, item_id):
    from .models import CartItem

    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=400)

    cart = _get_or_create_cart(request)
    item = get_object_or_404(CartItem, pk=item_id, cart=cart)
    item.delete()
    return JsonResponse({
        'ok': True,
        'cart_count': sum(i.quantity for i in cart.items.all()),
        'cart_total': f"{cart.total_price():.2f}",
    })


def view_cart(request):
    cart = _get_or_create_cart(request)
    return render(request, 'store/cart.html', {'cart': cart})


@login_required
def checkout(request):
    from .models import Order, OrderItem

    # Block farmers from checkout
    if hasattr(request.user, 'farmer_profile'):
        messages.error(request, 'Farmers cannot place orders. Please use a buyer account.')
        return redirect('store:home')

    cart = _get_or_create_cart(request)
    if not cart.items.exists():
        messages.error(request, 'Your cart is empty.')
        return redirect('store:home')

    if request.method == 'POST':
        order = Order.objects.create(user=request.user)
        total = 0
        for ci in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=ci.product,
                quantity=ci.quantity,
                price=ci.product.price,
            )
            total += ci.product.price * ci.quantity
        order.total_price = total
        order.save()

        cart.items.all().delete()
        try:
            del request.session['cart_id']
        except KeyError:
            pass

        messages.success(request, 'Order placed successfully.')
        return redirect('store:order_history')

    return render(request, 'store/checkout.html', {'cart': cart})


@login_required
def order_history(request):
    orders = request.user.orders.all().order_by('-created_at')
    return render(request, 'store/orders.html', {'orders': orders})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, 'store/order_detail.html', {'order': order})


@login_required
def cancel_order(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    if request.method == 'POST':
        if order.status == 'PENDING':
            order.status = 'CANCELLED'
            order.save()
            messages.success(request, 'Order cancelled successfully.')
        else:
            messages.error(request, 'Only pending orders can be cancelled.')
    return redirect('store:order_history')