from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from .models import UserProfile


User = get_user_model()


def _safe_redirect_url(request):
    next_url = request.POST.get("next") or request.GET.get("next")

    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return next_url

    return "dashboard"


@login_required(login_url='sign_in')
def profile(request):
    return render(request, 'profile.html')


def sign_in(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect(_safe_redirect_url(request))

        messages.error(request, "Invalid username or password.")

    return render(request, 'sign_in.html', {"next": request.GET.get("next", "")})


def sign_up(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        accepted_terms = request.POST.get("terms") == "on"

        if not username or not email or not password:
            messages.error(request, "Name, email, and password are required.")
            return render(request, 'sign_up.html')

        if not accepted_terms:
            messages.error(request, "Please accept the terms and conditions.")
            return render(request, 'sign_up.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, "This username is already taken.")
            return render(request, 'sign_up.html')

        if User.objects.filter(email=email).exists():
            messages.error(request, "This email is already registered.")
            return render(request, 'sign_up.html')

        try:
            validate_password(password)
        except ValidationError as error:
            for message in error.messages:
                messages.error(request, message)
            return render(request, 'sign_up.html')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
        )
        UserProfile.objects.get_or_create(user=user)
        messages.success(request, "Account created. Please sign in.")
        return redirect("sign_in")

    return render(request, 'sign_up.html')


@login_required(login_url='sign_in')
def sign_out(request):
    logout(request)
    messages.success(request, "You have been signed out.")
    return redirect("sign_in")
