from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm, StyledAuthenticationForm


def _auth_context(request, active_tab, login_form=None, register_form=None):
    return {
        'login_form': login_form or StyledAuthenticationForm(request),
        'register_form': register_form or RegisterForm(),
        'active_tab': active_tab,
    }


def login_view(request):
    if request.user.is_authenticated:
        return redirect('store:home')

    if request.method == 'POST':
        login_form = StyledAuthenticationForm(request, data=request.POST)
        if login_form.is_valid():
            login(request, login_form.get_user())
            messages.success(request, f"Welcome back, {request.user.get_username()}!")
            next_url = request.POST.get('next') or request.GET.get('next')
            return redirect(next_url or 'store:home')
        return render(request, 'accounts/auth.html', _auth_context(request, 'login', login_form=login_form))

    return render(request, 'accounts/auth.html', _auth_context(request, 'login'))


def register(request):
    if request.user.is_authenticated:
        return redirect('store:home')

    if request.method == 'POST':
        register_form = RegisterForm(request.POST)
        if register_form.is_valid():
            user = register_form.save()
            login(request, user)
            messages.success(request, "Welcome! Your account has been created.")
            return redirect('store:home')
        return render(request, 'accounts/auth.html', _auth_context(request, 'register', register_form=register_form))

    return render(request, 'accounts/auth.html', _auth_context(request, 'register'))


@login_required
def profile(request):
    return render(request, 'accounts/profile.html')
