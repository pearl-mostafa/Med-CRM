from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.views.generic import CreateView
from django.urls import reverse_lazy


# ─────────────────────────────────────────────────────────────
# Register View
# Lets a new user create an account using Django's built-in
# UserCreationForm (username + password fields).
#
# After a successful registration, the user is immediately
# logged in via login() so they don't have to sign in again.
# They are then redirected to the dashboard (success_url).
#
# Note: new accounts created here are regular users (is_superuser=False).
# Superuser accounts must be created via the Django admin or
# the createsuperuser management command.
# ─────────────────────────────────────────────────────────────

class RegisterView(CreateView):
    form_class    = UserCreationForm
    template_name = 'crm/register.html'
    success_url   = reverse_lazy('dashboard')

    def form_valid(self, response):
        # Call the parent method first — this saves the new user to the database
        result = super().form_valid(response)
        # self.object is the newly created User instance
        # login() starts a session so the user is authenticated immediately
        login(self.request, self.object)
        return result
