from django.http import Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from cart.cart import Cart
from .models import Order, OrderItem
from .forms import OrderCreateForm, OrderTrackForm
from .emails import send_order_confirmation_email


def checkout(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.warning(request, "Your cart is empty.")
        return redirect('store:product_list')

    initial = {}
    if request.user.is_authenticated:
        initial = {
            'full_name': request.user.get_full_name(),
            'email': request.user.email,
        }

    if request.method == 'POST':
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                order = form.save(commit=False)
                if request.user.is_authenticated:
                    order.user = request.user
                order.save()

                for item in cart:
                    product = item['product']
                    quantity = item['quantity']
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        product_name=product.name,
                        price=item['price'],
                        quantity=quantity,
                    )
                    # reduce stock
                    if product.stock >= quantity:
                        product.stock -= quantity
                    else:
                        product.stock = 0
                    product.save(update_fields=['stock'])

                cart.clear()

            send_order_confirmation_email(order)
            # Remember this order for the guest-checkout case below, so the
            # success page can be shown without requiring login.
            request.session['last_order_id'] = order.id
            return redirect('orders:order_success', order_id=order.id)
    else:
        form = OrderCreateForm(initial=initial)

    return render(request, 'orders/checkout.html', {'cart': cart, 'form': form})


def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    # Guard against order-ID enumeration: only the order's own account (if
    # any), or the guest who just placed it in this session, may view it.
    is_owner = request.user.is_authenticated and order.user_id == request.user.id
    is_guest_who_just_ordered = request.session.get('last_order_id') == order.id
    if not (is_owner or is_guest_who_just_ordered):
        raise Http404

    return render(request, 'orders/order_success.html', {'order': order})


@login_required
def order_history(request):
    orders = request.user.orders.all().prefetch_related('items')
    return render(request, 'orders/order_history.html', {'orders': orders})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'orders/order_detail.html', {'order': order})


@login_required
def track_order(request):
    """Lookup page for logged-in users: find the status of one of their own
    orders using the order number + the email used at checkout. Scoped to
    request.user so no one can look up an order that isn't theirs."""
    order = None
    if request.method == 'POST':
        form = OrderTrackForm(request.POST, user=request.user)
        if form.is_valid():
            order = form.cleaned_data['order']
    else:
        form = OrderTrackForm(user=request.user)

    return render(request, 'orders/track_order.html', {'form': form, 'order': order})


def track_order_by_token(request, tracking_number):
    """Public tracking page reachable straight from the link in the order
    confirmation / status update emails - no login required."""
    order = get_object_or_404(Order, tracking_number=tracking_number)
    return render(request, 'orders/track_result.html', {'order': order})
