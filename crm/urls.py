from django.urls import path
from . import views

# ─────────────────────────────────────────────────────────────
# CRM App URL Patterns
# Each path() maps a browser URL to a view class.
# The name= argument lets templates and views reference a URL
# by name (e.g. reverse('lead-list')) instead of hardcoding
# the path — so if the URL changes, only this file needs updating.
# ─────────────────────────────────────────────────────────────

urlpatterns = [

    # ── Dashboard ──────────────────────────────────────────────
    # The root URL ('/') shows the stats dashboard after login.
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),

    # ── Customer URLs ──────────────────────────────────────────
    # Standard CRUD: list → detail → create → edit → delete
    path('customers/',                 views.CustomerListView.as_view(),   name='customer-list'),
    path('customers/<int:pk>/',        views.CustomerDetailView.as_view(), name='customer-detail'),
    path('customers/create/',          views.CustomerCreateView.as_view(), name='customer-create'),
    path('customers/<int:pk>/edit/',   views.CustomerUpdateView.as_view(), name='customer-edit'),
    path('customers/<int:pk>/delete/', views.CustomerDeleteView.as_view(), name='customer-delete'),

    # ── Lead URLs ──────────────────────────────────────────────
    path('leads/',                 views.LeadListView.as_view(),   name='lead-list'),
    path('leads/<int:pk>/',        views.LeadDetailView.as_view(), name='lead-detail'),
    path('leads/create/',          views.LeadCreateView.as_view(), name='lead-create'),
    path('leads/<int:pk>/edit/',   views.LeadUpdateView.as_view(), name='lead-edit'),
    path('leads/<int:pk>/delete/', views.LeadDeleteView.as_view(), name='lead-delete'),

    # ── Lead Status Change ─────────────────────────────────────
    # new_status is captured from the URL and passed to the view.
    # Example: POST /leads/5/status/contacted/ moves lead 5 to Contacted.
    # Only accepts POST — the template uses a <form method="post"> button.
    path('leads/<int:pk>/status/<str:new_status>/', views.LeadStatusChangeView.as_view(), name='lead-status-change'),

    # ── Activity URLs ──────────────────────────────────────────
    # Create: URL includes lead_pk so the view knows which lead to attach the activity to.
    # Complete: URL includes the activity pk to mark it as done.
    path('leads/<int:lead_pk>/activities/create/', views.ActivityCreateView.as_view(),  name='activity-create'),
    path('activities/<int:pk>/complete/',          views.ActivityCompleteView.as_view(), name='activity-complete'),
]
