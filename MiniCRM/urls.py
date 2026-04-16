from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.views.generic import RedirectView
from crm.views_auth import RegisterView

# ─────────────────────────────────────────────────────────────
# Project-Level URL Configuration
# This file is the entry point for all URL routing.
# Django reads this file first, then follows include() calls
# into each app's own urls.py.
# ─────────────────────────────────────────────────────────────

urlpatterns = [

    # Root URL — redirect to login page
    path('', RedirectView.as_view(url='/login/')),

    # Django's built-in admin panel — available at /admin/
    path('admin/', admin.site.urls),

    # ── Authentication URLs ────────────────────────────────────
    # Django's built-in LoginView renders the login form and
    # handles authentication — we just point it at our template.
    # LogoutView requires a POST request (Django 5 security requirement)
    # so the template uses a form button, not a plain <a> link.
    # RegisterView is our custom view in crm/views_auth.py.
    path('login/',    auth_views.LoginView.as_view(template_name='crm/login.html'), name='login'),
    path('logout/',   auth_views.LogoutView.as_view(),                               name='logout'),
    path('register/', RegisterView.as_view(),                                         name='register'),

    # ── CRM App URLs ───────────────────────────────────────────
    # include() delegates all remaining URL matching to crm/urls.py.
    # The empty prefix '' means CRM URLs start at the root (e.g. /leads/, /customers/).
    path('', include('crm.urls')),
]
