from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView, View
)
from django.contrib import messages
from .models import Customer, Lead, Activity
from .forms import CustomerForm, LeadForm, ActivityForm


# ─────────────────────────────────────────────────────────────
# Access Control Helper
# Returns the correct Lead queryset based on who is logged in.
#   - Superusers can see and manage ALL leads across the whole team.
#   - Regular users can only see leads that are assigned to them.
# This function is used in every lead-related view so access
# control logic is written once and reused consistently.
# ─────────────────────────────────────────────────────────────

def _user_lead_qs(user):
    if user.is_superuser:
        return Lead.objects.all()
    return Lead.objects.filter(assigned_to=user)


# ─────────────────────────────────────────────────────────────
# Dashboard View
# The home page after login. Shows summary statistics and
# the 5 most recent activities.
# LoginRequiredMixin redirects unauthenticated users to /login/
# automatically — no manual check needed.
# Stats are scoped to the current user's leads (not global),
# so each salesperson sees their own pipeline numbers.
# ─────────────────────────────────────────────────────────────

class DashboardView(LoginRequiredMixin, View):
    def get(self, request):
        lead_qs           = _user_lead_qs(request.user)
        total_customers   = Customer.objects.count()
        total_leads       = lead_qs.count()
        new_leads         = lead_qs.filter(status='new').count()
        won_leads         = lead_qs.filter(status='won').count()
        lost_leads        = lead_qs.filter(status='lost').count()
        # Only show activities for leads the user can access
        recent_activities = Activity.objects.filter(
            lead__in=lead_qs
        ).order_by('-date')[:5]
        return render(request, 'crm/dashboard.html', {
            'total_customers':    total_customers,
            'total_leads':        total_leads,
            'new_leads':          new_leads,
            'won_leads':          won_leads,
            'lost_leads':         lost_leads,
            'recent_activities':  recent_activities,
        })


# ─────────────────────────────────────────────────────────────
# Customer Views
# Standard CRUD views for the Customer model.
# All require login — LoginRequiredMixin handles the redirect.
# Customers are not access-restricted by user; any logged-in
# user can see and manage all customers.
# ─────────────────────────────────────────────────────────────

class CustomerListView(LoginRequiredMixin, ListView):
    model               = Customer
    template_name       = 'crm/customer_list.html'
    context_object_name = 'customers'

    def get_queryset(self):
        # Start with all customers, then apply the search filter if ?q= is in the URL
        queryset = Customer.objects.all()
        query = self.request.GET.get('q')
        if query:
            # Filter by name OR email — the | operator combines two querysets
            queryset = queryset.filter(name__icontains=query) | queryset.filter(email__icontains=query)
        return queryset


class CustomerDetailView(LoginRequiredMixin, DetailView):
    model               = Customer
    template_name       = 'crm/customer_detail.html'
    context_object_name = 'customer'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        # Filter the leads shown on this page to only those the current user can access.
        # Without this, customer.leads.all in the template would expose every lead
        # for this customer — including leads assigned to other salespeople.
        ctx['customer_leads'] = _user_lead_qs(self.request.user).filter(customer=self.object)
        return ctx


class CustomerCreateView(LoginRequiredMixin, CreateView):
    model         = Customer
    form_class    = CustomerForm
    template_name = 'crm/customer_form.html'
    success_url   = reverse_lazy('customer-list')  # redirect here after successful save

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = 'Add Customer'  # passed to the template to set the page heading
        return ctx


class CustomerUpdateView(LoginRequiredMixin, UpdateView):
    model         = Customer
    form_class    = CustomerForm
    template_name = 'crm/customer_form.html'
    success_url   = reverse_lazy('customer-list')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = 'Edit Customer'
        return ctx


class CustomerDeleteView(LoginRequiredMixin, DeleteView):
    model         = Customer
    template_name = 'crm/customer_confirm_delete.html'
    success_url   = reverse_lazy('customer-list')


# ─────────────────────────────────────────────────────────────
# Lead List View
# Shows the lead pipeline as a table.
# Access control: regular users only see their assigned leads.
# Superusers see everything.
# Three optional GET filters (status, customer, user) let users
# narrow the list without reloading the whole page.
# ─────────────────────────────────────────────────────────────

class LeadListView(LoginRequiredMixin, ListView):
    model               = Lead
    template_name       = 'crm/lead_list.html'
    context_object_name = 'leads'

    def get_queryset(self):
        # Start with only the leads this user is allowed to see
        queryset = _user_lead_qs(self.request.user)

        # Apply optional filters from the URL query string
        status   = self.request.GET.get('status')
        customer = self.request.GET.get('customer')
        user     = self.request.GET.get('user')

        if status:
            queryset = queryset.filter(status=status)
        if customer:
            queryset = queryset.filter(customer_id=customer)
        if user:
            # Only meaningful for superusers; regular users already see their own leads
            queryset = queryset.filter(assigned_to_id=user)
        return queryset

    def get_context_data(self, **kwargs):
        # Pass the filter options to the template so dropdowns are populated
        ctx = super().get_context_data(**kwargs)
        ctx['customers'] = Customer.objects.all()
        from django.contrib.auth.models import User
        ctx['users']     = User.objects.all()
        ctx['statuses']  = Lead.STATUS_CHOICES
        return ctx


# ─────────────────────────────────────────────────────────────
# Lead Detail View
# Shows full lead information plus its activity log.
# get_queryset() enforces access control — Django's CBV machinery
# automatically returns 404 if the lead is not in the queryset,
# so a regular user cannot access another user's lead even by
# typing the URL directly.
# ─────────────────────────────────────────────────────────────

class LeadDetailView(LoginRequiredMixin, DetailView):
    model               = Lead
    template_name       = 'crm/lead_detail.html'
    context_object_name = 'lead'

    def get_queryset(self):
        # Restricts which lead can be fetched — returns 404 for unauthorised access
        return _user_lead_qs(self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        # Pass the blank activity form for the inline "Add Activity" form on the detail page
        ctx['activity_form'] = ActivityForm()
        # Pass the allowed next statuses so the template only shows valid transition buttons
        ctx['valid_transitions'] = Lead.VALID_TRANSITIONS.get(self.object.status, [])
        return ctx


class LeadCreateView(LoginRequiredMixin, CreateView):
    model         = Lead
    form_class    = LeadForm
    template_name = 'crm/lead_form.html'
    success_url   = reverse_lazy('lead-list')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = 'Add Lead'
        return ctx


# ─────────────────────────────────────────────────────────────
# Lead Update / Delete Views
# get_queryset() is overridden in both so that a regular user
# cannot edit or delete a lead that isn't assigned to them —
# even if they construct the URL manually.
# ─────────────────────────────────────────────────────────────

class LeadUpdateView(LoginRequiredMixin, UpdateView):
    model         = Lead
    form_class    = LeadForm
    template_name = 'crm/lead_form.html'
    success_url   = reverse_lazy('lead-list')

    def get_queryset(self):
        return _user_lead_qs(self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = 'Edit Lead'
        return ctx


class LeadDeleteView(LoginRequiredMixin, DeleteView):
    model         = Lead
    template_name = 'crm/lead_confirm_delete.html'
    success_url   = reverse_lazy('lead-list')

    def get_queryset(self):
        return _user_lead_qs(self.request.user)


# ─────────────────────────────────────────────────────────────
# Lead Status Change View
# Handles the POST request when a user clicks a transition button
# (e.g. "Move to Contacted") on the lead detail page.
#
# Flow:
#   1. Fetch the lead — returns 404 if not accessible to this user.
#   2. Check can_transition_to() against the pipeline rules.
#   3. If valid: save the new status AND automatically create an
#      Activity note so there is a permanent audit trail.
#   4. If invalid: show an error message and do nothing.
# ─────────────────────────────────────────────────────────────

class LeadStatusChangeView(LoginRequiredMixin, View):
    def post(self, request, pk, new_status):
        # Access-controlled fetch — regular users can only change their own leads
        lead = get_object_or_404(_user_lead_qs(request.user), pk=pk)

        if lead.can_transition_to(new_status):
            old_status = lead.status
            lead.status = new_status
            lead.save()

            # Automatically log the status change as an Activity for the audit trail
            Activity.objects.create(
                activity_type='note',
                description=f'Status changed from {old_status} to {new_status}',
                lead=lead,
                created_by=request.user,
            )
            messages.success(request, f'Lead status updated to {new_status}.')
        else:
            messages.error(request, f'Invalid status transition from {lead.status} to {new_status}.')

        return redirect('lead-detail', pk=pk)


# ─────────────────────────────────────────────────────────────
# Activity Create View
# Handles the "Add Activity" form submitted from the lead detail page.
# The lead_pk comes from the URL, not the form, so the user cannot
# tamper with it — we still validate ownership via _user_lead_qs.
# created_by is set automatically to the logged-in user.
# ─────────────────────────────────────────────────────────────

class ActivityCreateView(LoginRequiredMixin, CreateView):
    model      = Activity
    form_class = ActivityForm

    def form_valid(self, form):
        # Confirm the lead belongs to this user before attaching the activity
        lead = get_object_or_404(_user_lead_qs(self.request.user), pk=self.kwargs['lead_pk'])
        form.instance.lead       = lead
        form.instance.created_by = self.request.user  # always set server-side, never from form input
        form.save()
        messages.success(self.request, 'Activity added.')
        return redirect('lead-detail', pk=lead.pk)

    def form_invalid(self, form):
        # If validation fails, just redirect back — the lead detail page will re-show the form
        lead = get_object_or_404(_user_lead_qs(self.request.user), pk=self.kwargs['lead_pk'])
        return redirect('lead-detail', pk=lead.pk)


# ─────────────────────────────────────────────────────────────
# Activity Complete View
# Marks an activity as done.
# The lead__in filter ensures a regular user can only complete
# activities that belong to their own leads — not someone else's.
# ─────────────────────────────────────────────────────────────

class ActivityCompleteView(LoginRequiredMixin, View):
    def post(self, request, pk):
        # lead__in scopes the lookup: activity must belong to a lead the user can access
        activity = get_object_or_404(Activity, pk=pk, lead__in=_user_lead_qs(request.user))
        activity.completed = True
        activity.save()
        messages.success(request, 'Activity marked as completed.')
        return redirect('lead-detail', pk=activity.lead.pk)
