import uuid

from django.db import models
from django.conf import settings
from django.urls import reverse
from store.models import Product


class Order(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_PROCESSING = 'processing'
    STATUS_SHIPPED = 'shipped'
    STATUS_OUT_FOR_DELIVERY = 'out_for_delivery'
    STATUS_DELIVERED = 'delivered'
    STATUS_CANCELLED = 'cancelled'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_PROCESSING, 'Processing'),
        (STATUS_SHIPPED, 'Shipped'),
        (STATUS_OUT_FOR_DELIVERY, 'Out for Delivery'),
        (STATUS_DELIVERED, 'Delivered'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    # Ordered list used to render the tracking progress timeline.
    # Cancelled is intentionally excluded - it is rendered as a separate,
    # terminal state rather than a step on the happy path.
    TRACKING_STEPS = [
        STATUS_PENDING,
        STATUS_PROCESSING,
        STATUS_SHIPPED,
        STATUS_OUT_FOR_DELIVERY,
        STATUS_DELIVERED,
    ]

    STATUS_ICONS = {
        STATUS_PENDING: 'bi-hourglass-split',
        STATUS_PROCESSING: 'bi-gear-fill',
        STATUS_SHIPPED: 'bi-box-seam-fill',
        STATUS_OUT_FOR_DELIVERY: 'bi-truck',
        STATUS_DELIVERED: 'bi-check2-circle',
        STATUS_CANCELLED: 'bi-x-circle-fill',
    }

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name='orders',
        on_delete=models.SET_NULL, null=True, blank=True
    )
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    address = models.CharField(max_length=250)
    city = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100, default='')

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    tracking_number = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Order #{self.id}"

    def get_absolute_url(self):
        return reverse('orders:order_detail', args=[self.id])

    def get_tracking_url(self):
        return reverse('orders:track_by_token', args=[self.tracking_number])

    def get_total_cost(self):
        return sum(item.get_cost() for item in self.items.all())

    def get_total_items(self):
        return sum(item.quantity for item in self.items.all())

    def get_status_icon(self):
        return self.STATUS_ICONS.get(self.status, 'bi-circle')

    def get_tracking_progress(self):
        """
        Returns a list of dicts describing each step of the tracking timeline,
        each with the step's status key, label, icon and state
        ('complete', 'current' or 'upcoming'). Used to render the visual
        order-tracking progress bar.
        """
        if self.status == self.STATUS_CANCELLED:
            current_index = -1
        else:
            try:
                current_index = self.TRACKING_STEPS.index(self.status)
            except ValueError:
                current_index = -1

        steps = []
        for index, step_status in enumerate(self.TRACKING_STEPS):
            if self.status == self.STATUS_CANCELLED:
                state = 'upcoming'
            elif index < current_index:
                state = 'complete'
            elif index == current_index:
                state = 'current'
            else:
                state = 'upcoming'

            steps.append({
                'status': step_status,
                'label': dict(self.STATUS_CHOICES)[step_status],
                'icon': self.STATUS_ICONS[step_status],
                'state': state,
            })
        return steps

    def get_progress_percent(self):
        if self.status == self.STATUS_CANCELLED:
            return 0
        try:
            index = self.TRACKING_STEPS.index(self.status)
        except ValueError:
            return 0
        return int(index / (len(self.TRACKING_STEPS) - 1) * 100)


class OrderStatusHistory(models.Model):
    """Immutable log of every status transition an order goes through,
    used to render a detailed history on the tracking page."""
    order = models.ForeignKey(Order, related_name='status_history', on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=Order.STATUS_CHOICES)
    note = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']
        verbose_name_plural = 'Order status histories'

    def __str__(self):
        return f"Order #{self.order_id} -> {self.status}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, related_name='order_items', on_delete=models.SET_NULL, null=True)
    product_name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return str(self.id)

    def get_cost(self):
        return self.price * self.quantity
