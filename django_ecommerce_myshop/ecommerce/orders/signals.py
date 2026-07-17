from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver

from .models import Order, OrderStatusHistory
from .emails import send_order_status_update_email


@receiver(pre_save, sender=Order)
def capture_previous_status(sender, instance, **kwargs):
    """Stash the status currently in the DB on the instance before it's
    overwritten, so post_save can tell whether it actually changed."""
    if instance.pk:
        try:
            instance._previous_status = (
                Order.objects.only('status').get(pk=instance.pk).status
            )
        except Order.DoesNotExist:
            instance._previous_status = None
    else:
        instance._previous_status = None


@receiver(post_save, sender=Order)
def record_status_change(sender, instance, created, **kwargs):
    """Keep an audit trail of every status an order passes through, and
    email the customer whenever an existing order's status changes -
    whether that happens in the admin, a management command, or the API."""
    if created:
        OrderStatusHistory.objects.create(order=instance, status=instance.status)
        return

    previous_status = getattr(instance, '_previous_status', None)
    if previous_status is not None and previous_status != instance.status:
        OrderStatusHistory.objects.create(order=instance, status=instance.status)
        send_order_status_update_email(instance, previous_status=previous_status)
