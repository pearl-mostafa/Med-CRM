from django.contrib import admin
from .models import Customer, Lead, Activity


# ─────────────────────────────────────────────────────────────
# Activity Inline
# Displays the list of activities directly inside the Lead admin
# page, so a manager can see all activities without navigating
# to a separate page.
# extra=0 means no blank rows are shown by default.
# readonly_fields prevents the admin from changing who created an activity.
# ─────────────────────────────────────────────────────────────

class ActivityInline(admin.TabularInline):
    model         = Activity
    extra         = 0
    fields        = ['activity_type', 'description', 'completed', 'created_by']
    readonly_fields = ['created_by']


# ─────────────────────────────────────────────────────────────
# Customer Admin
# list_display controls which columns appear in the customer table.
# list_filter adds a sidebar filter panel in the admin.
# search_fields enables the search box — queries name and email.
# ─────────────────────────────────────────────────────────────

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display  = ['name', 'email', 'phone', 'company', 'created_at']
    list_filter   = ['company', 'created_at']
    search_fields = ['name', 'email']


# ─────────────────────────────────────────────────────────────
# Custom Admin Action — mark_as_lost
# Appears as a bulk action in the Lead admin list.
# Lets a manager select multiple leads and close them all at once
# without opening each lead individually.
# ─────────────────────────────────────────────────────────────

def mark_as_lost(modeladmin, request, queryset):
    # queryset contains all leads the manager selected in the admin list
    queryset.update(status='lost')

# This text appears in the actions dropdown in the admin panel
mark_as_lost.short_description = 'Mark selected leads as Lost'


# ─────────────────────────────────────────────────────────────
# Lead Admin
# inlines = [ActivityInline] embeds the Activity table inside the
# Lead detail page in the admin — useful for managers to review
# the full history of a deal in one screen.
# actions = [mark_as_lost] adds the bulk-close action to the list.
# ─────────────────────────────────────────────────────────────

@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display  = ['title', 'customer', 'status', 'priority', 'assigned_to', 'created_at']
    list_filter   = ['status', 'priority', 'assigned_to']
    search_fields = ['title', 'customer__name']  # customer__name crosses the FK to search by customer name
    inlines       = [ActivityInline]
    actions       = [mark_as_lost]


# ─────────────────────────────────────────────────────────────
# Activity Admin
# Standalone admin page for all activities across all leads.
# Useful for managers auditing what calls/emails have been made.
# ─────────────────────────────────────────────────────────────

@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display  = ['activity_type', 'lead', 'completed', 'created_by', 'date']
    list_filter   = ['activity_type', 'completed']
    search_fields = ['description', 'lead__title']
