from django import forms
from .models import Customer, Lead, Activity


# ─────────────────────────────────────────────────────────────
# ModelForm classes
# Django's ModelForm automatically generates form fields from
# a model. The Meta class tells it which model to use and which
# fields to include. Validation (e.g. required fields, email
# format, unique email) is handled automatically based on the
# model's field definitions — no manual validation needed.
# ─────────────────────────────────────────────────────────────


class CustomerForm(forms.ModelForm):
    # Used in CustomerCreateView and CustomerUpdateView.
    # Renders name, email, phone, company as HTML input fields.
    # Unique email validation comes from the model (email = EmailField(unique=True)).
    class Meta:
        model  = Customer
        fields = ['name', 'email', 'phone', 'company']


class LeadForm(forms.ModelForm):
    # Used in LeadCreateView and LeadUpdateView.
    # The 'customer' and 'assigned_to' fields render as dropdowns
    # because they are ForeignKey fields on the model.
    class Meta:
        model  = Lead
        fields = ['title', 'description', 'status', 'priority', 'customer', 'assigned_to']


class ActivityForm(forms.ModelForm):
    # Used on the lead detail page for the inline "Add Activity" form.
    # Only asks for type and description — lead and created_by are
    # set automatically in ActivityCreateView, not from user input.
    class Meta:
        model  = Activity
        fields = ['activity_type', 'description']
