from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from store.models import Product
from .cart import Cart
from .forms import CartAddProductForm

@login_required
@require_POST
def cart_add(request, product_id):
    
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id, available=True)
    form = CartAddProductForm(request.POST)
    if form.is_valid():
        cd = form.cleaned_data
        if not product.in_stock:
            messages.error(request, f"Sorry, {product.name} is out of stock.")
        else:
            cart.add(product=product, quantity=cd['quantity'], override_quantity=cd['override'])
            messages.success(request, f"Added {product.name} to your cart.")
    next_url = request.POST.get('next') or 'cart:cart_detail'
    return redirect(next_url)

@login_required
@require_POST
def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    messages.info(request, f"Removed {product.name} from your cart.")
    return redirect('cart:cart_detail')

@login_required
@require_POST
def cart_update(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    try:
        quantity = int(request.POST.get('quantity', 1))
    except (TypeError, ValueError):
        quantity = 1
    if quantity <= 0:
        cart.remove(product)
    else:
        cart.add(product=product, quantity=quantity, override_quantity=True)
    return redirect('cart:cart_detail')

@login_required
def cart_detail(request):
    cart = Cart(request)
    return render(request, 'cart/cart_detail.html', {'cart': cart})
