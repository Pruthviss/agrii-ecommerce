from .models import Cart


def cart_summary(request):
    """Expose cart count to all templates for server-side initial rendering."""
    cart = None

    if getattr(request, 'user', None) and request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
    else:
        cart_id = request.session.get('cart_id')
        if cart_id:
            cart = Cart.objects.filter(pk=cart_id).first()

    if not cart:
        return {'cart_count': 0}

    count = sum(item.quantity for item in cart.items.all())
    return {'cart_count': count}
