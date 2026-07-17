from django import forms
from .models import Order


class OrderTrackForm(forms.Form):
    order_id = forms.IntegerField(
        min_value=1,
        label='Order Number',
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 1024'}),
    )
    email = forms.EmailField(
        label='Email Address',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email used at checkout'}),
    )

    def __init__(self, *args, user=None, **kwargs):
        # The logged-in user performing the lookup. Required so the query
        # below can be scoped to their own orders only - without this an
        # authenticated user could type in any order number/email pair and
        # see someone else's order.
        self.user = user
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        order_id = cleaned_data.get('order_id')
        email = cleaned_data.get('email')
        if order_id and email:
            try:
                cleaned_data['order'] = Order.objects.get(
                    id=order_id, email__iexact=email, user=self.user
                )
            except Order.DoesNotExist:
                raise forms.ValidationError(
                    "We couldn't find an order matching that order number and email address "
                    "on your account."
                )
        return cleaned_data


class OrderCreateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['full_name', 'email', 'phone', 'address', 'city', 'postal_code', 'country']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email address'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone number'}),
            'address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Street address'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'}),
            'postal_code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Postal code'}),
            'country': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Country'}),
        }
