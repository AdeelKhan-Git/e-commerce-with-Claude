"""
Email notification helpers for the orders app.

Two emails are sent automatically by the application:

1. Order confirmation - sent once, right after checkout succeeds.
2. Order status update - sent every time an order's status changes
   (typically triggered from the Django admin).

Both are triggered from orders/signals.py so that they fire no matter
where in the codebase an Order is created or updated (admin, shell,
management command, etc.) without views having to remember to call them.
"""
import logging

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.urls import reverse

logger = logging.getLogger(__name__)


def _build_absolute_url(path):
    """Builds an absolute URL for links inside emails using SITE_URL,
    since emails are usually sent outside of a request/response cycle."""
    base = settings.SITE_URL.rstrip('/')
    return f"{base}{path}"


def _send_order_email(order, subject, template_prefix, extra_context=None):
    tracking_path = reverse('orders:track_by_token', args=[order.tracking_number])
    context = {
        'order': order,
        'items': order.items.all(),
        'tracking_url': _build_absolute_url(tracking_path),
        'site_name': getattr(settings, 'SITE_NAME', 'AURELLE'),
    }
    if extra_context:
        context.update(extra_context)

    text_body = render_to_string(f'{template_prefix}.txt', context)
    html_body = render_to_string(f'{template_prefix}.html', context)

    email = EmailMultiAlternatives(
        subject=subject,
        body=text_body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[order.email],
    )
    email.attach_alternative(html_body, 'text/html')

    try:
        email.send(fail_silently=False)
    except Exception:
        # Never let a mail-server hiccup break checkout or an admin's
        # status update - just log it so it can be investigated.
        logger.exception("Failed to send order email for order #%s", order.id)


def send_order_confirmation_email(order):
    """Sent immediately after a customer places an order."""
    _send_order_email(
        order,
        subject=f"Order Confirmed - #{order.id} | {getattr(settings, 'SITE_NAME', 'AURELLE')}",
        template_prefix='emails/order_confirmation',
    )


def send_order_status_update_email(order, previous_status=None):
    """Sent whenever an order's status changes (e.g. from the admin)."""
    _send_order_email(
        order,
        subject=f"Order #{order.id} Update - {order.get_status_display()} | {getattr(settings, 'SITE_NAME', 'AURELLE')}",
        template_prefix='emails/order_status_update',
        extra_context={'previous_status': previous_status},
    )
