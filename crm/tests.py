from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Customer, Lead, Activity


# ═════════════════════════════════════════════════════════════
# Model Tests
# These tests verify that the database models work correctly
# on their own, without involving views or HTTP requests.
# ═════════════════════════════════════════════════════════════


class CustomerModelTest(TestCase):

    def setUp(self):
        # Create a Customer object to use in all tests in this class
        self.customer = Customer.objects.create(
            name='Ahmed Ali',
            email='ahmed@test.com',
            phone='0501234567',
            company='Test Corp',
        )

    def test_customer_created(self):
        """Customer is created with correct data"""
        self.assertEqual(self.customer.name, 'Ahmed Ali')
        self.assertEqual(self.customer.email, 'ahmed@test.com')

    def test_customer_str(self):
        """Customer __str__ returns name — used in dropdowns and the admin panel"""
        self.assertEqual(str(self.customer), 'Ahmed Ali')

    def test_customer_email_unique(self):
        """Creating a customer with duplicate email raises an error.
        The unique=True constraint on the email field enforces this at the database level."""
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            Customer.objects.create(name='Other', email='ahmed@test.com')


class LeadModelTest(TestCase):

    def setUp(self):
        self.user     = User.objects.create_user(username='testuser', password='pass1234')
        self.customer = Customer.objects.create(name='Sara', email='sara@test.com')
        self.lead     = Lead.objects.create(
            title='Big Deal',
            status='new',
            priority=3,
            customer=self.customer,
            assigned_to=self.user,
        )

    def test_lead_created(self):
        """Lead is created with correct data"""
        self.assertEqual(self.lead.title, 'Big Deal')
        self.assertEqual(self.lead.status, 'new')
        self.assertEqual(self.lead.priority, 3)

    def test_lead_str(self):
        """Lead __str__ returns title — used in dropdowns and activity logs"""
        self.assertEqual(str(self.lead), 'Big Deal')

    def test_valid_transition(self):
        """new -> contacted is a valid transition in the pipeline.
        can_transition_to() checks the VALID_TRANSITIONS dict on the model."""
        self.assertTrue(self.lead.can_transition_to('contacted'))

    def test_invalid_transition(self):
        """new -> won is NOT a valid transition — you can't skip steps in the pipeline."""
        self.assertFalse(self.lead.can_transition_to('won'))

    def test_lost_from_any_status(self):
        """Lost is always a valid transition from new, contacted, and qualified.
        Any deal can be closed as lost at any stage."""
        for status in ['new', 'contacted', 'qualified']:
            self.lead.status = status
            self.assertTrue(self.lead.can_transition_to('lost'))

    def test_no_transition_from_won(self):
        """Won is a final status — the VALID_TRANSITIONS entry is an empty list,
        meaning there is no way out once a deal is won."""
        self.lead.status = 'won'
        self.assertEqual(Lead.VALID_TRANSITIONS['won'], [])


class ActivityModelTest(TestCase):

    def setUp(self):
        self.user     = User.objects.create_user(username='user2', password='pass1234')
        self.customer = Customer.objects.create(name='Khalid', email='khalid@test.com')
        self.lead     = Lead.objects.create(title='Deal A', status='new', customer=self.customer)
        self.activity = Activity.objects.create(
            activity_type='call',
            description='Called the client',
            lead=self.lead,
            created_by=self.user,
        )

    def test_activity_created(self):
        """Activity is created with correct type and defaults to not completed"""
        self.assertEqual(self.activity.activity_type, 'call')
        self.assertFalse(self.activity.completed)

    def test_activity_str(self):
        """Activity __str__ shows type and lead title — used in the admin and logs"""
        self.assertEqual(str(self.activity), 'call - Deal A')


# ═════════════════════════════════════════════════════════════
# Authentication View Tests
# These tests verify login, logout, and page protection.
# LoginRequiredMixin redirects unauthenticated users to /login/.
# ═════════════════════════════════════════════════════════════


class AuthViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user   = User.objects.create_user(username='viewuser', password='pass1234')

    def test_login_page_loads(self):
        """Login page is accessible without authentication — it's the public entry point"""
        response = self.client.get('/login/')
        self.assertEqual(response.status_code, 200)

    def test_redirect_when_not_logged_in(self):
        """Dashboard redirects to login if user is not authenticated.
        LoginRequiredMixin adds ?next=/ so the user is sent back after logging in."""
        response = self.client.get('/')
        self.assertRedirects(response, '/login/?next=/')

    def test_login_works(self):
        """User can log in with correct credentials and is redirected to the dashboard"""
        response = self.client.post('/login/', {'username': 'viewuser', 'password': 'pass1234'})
        self.assertRedirects(response, '/')

    def test_dashboard_after_login(self):
        """Dashboard returns HTTP 200 for an authenticated user"""
        self.client.login(username='viewuser', password='pass1234')
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)


# ═════════════════════════════════════════════════════════════
# Lead Status Change View Tests
# These tests verify the pipeline workflow:
# valid transitions update the lead and auto-log an activity,
# invalid transitions are silently rejected.
# ═════════════════════════════════════════════════════════════


class LeadStatusChangeViewTest(TestCase):

    def setUp(self):
        self.client   = Client()
        self.user     = User.objects.create_user(username='sales', password='pass1234')
        self.customer = Customer.objects.create(name='Omar', email='omar@test.com')
        self.lead     = Lead.objects.create(
            title='Test Lead',
            status='new',
            customer=self.customer,
            assigned_to=self.user,   # assigned to the logged-in user
        )
        self.client.login(username='sales', password='pass1234')

    def test_valid_status_change(self):
        """Valid status change (new -> contacted) updates the lead in the database"""
        response = self.client.post(f'/leads/{self.lead.pk}/status/contacted/')
        self.lead.refresh_from_db()
        self.assertEqual(self.lead.status, 'contacted')
        # An activity note should be auto-created as an audit trail
        self.assertEqual(Activity.objects.filter(lead=self.lead).count(), 1)

    def test_invalid_status_change(self):
        """Invalid status change (new -> won) is rejected — lead stays at 'new'.
        The pipeline rules in VALID_TRANSITIONS prevent skipping stages."""
        response = self.client.post(f'/leads/{self.lead.pk}/status/won/')
        self.lead.refresh_from_db()
        self.assertEqual(self.lead.status, 'new')

    def test_activity_auto_logged_on_status_change(self):
        """When status changes, an Activity note is automatically created.
        This gives the team a full audit trail of every status change."""
        self.client.post(f'/leads/{self.lead.pk}/status/contacted/')
        activity = Activity.objects.filter(lead=self.lead).first()
        self.assertIn('new', activity.description)
        self.assertIn('contacted', activity.description)


# ═════════════════════════════════════════════════════════════
# Customer CRUD Tests
# Basic smoke tests to confirm the create and list views work.
# ═════════════════════════════════════════════════════════════


class CustomerCRUDTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user   = User.objects.create_user(username='crmuser', password='pass1234')
        self.client.login(username='crmuser', password='pass1234')

    def test_create_customer(self):
        """Submitting the customer form creates a new Customer and redirects to the list"""
        response = self.client.post('/customers/create/', {
            'name': 'New Customer',
            'email': 'new@test.com',
            'phone': '050000000',
            'company': 'XYZ',
        })
        self.assertRedirects(response, '/customers/')
        self.assertTrue(Customer.objects.filter(email='new@test.com').exists())

    def test_customer_list_loads(self):
        """Customer list page loads correctly for an authenticated user"""
        response = self.client.get('/customers/')
        self.assertEqual(response.status_code, 200)


# ═════════════════════════════════════════════════════════════
# Lead Access Control Tests
# These tests verify the core security rule:
#   - Regular users can ONLY access leads assigned to them.
#   - Superusers can access ALL leads.
#
# All "other cannot" tests expect HTTP 404 — the view uses
# get_queryset() with _user_lead_qs() so Django returns 404
# rather than 403 when the object isn't in the queryset.
# ═════════════════════════════════════════════════════════════


class LeadAccessControlTest(TestCase):

    def setUp(self):
        self.client = Client()

        # owner: the salesperson assigned to the lead
        self.owner     = User.objects.create_user(username='owner', password='pass1234')
        # other: a different regular user — should be denied on every lead operation
        self.other     = User.objects.create_user(username='other', password='pass1234')
        # superuser: full access to everything
        self.superuser = User.objects.create_superuser(username='admin', password='pass1234')

        self.customer = Customer.objects.create(name='Acme', email='acme@test.com')

        # This lead is assigned to owner — other has no access to it
        self.lead = Lead.objects.create(
            title='Secret Deal',
            status='new',
            customer=self.customer,
            assigned_to=self.owner,
        )

        # An activity on that lead
        self.activity = Activity.objects.create(
            activity_type='call',
            description='Initial call',
            lead=self.lead,
            created_by=self.owner,
        )

    def _login(self, user):
        self.client.force_login(user)

    # ── Regular user — denied on another user's lead ──────────

    def test_other_cannot_view_lead_detail(self):
        """Non-owner gets 404 on another user's lead detail.
        get_queryset() in LeadDetailView filters by assigned_to, so the lead is not found."""
        self._login(self.other)
        response = self.client.get(f'/leads/{self.lead.pk}/')
        self.assertEqual(response.status_code, 404)

    def test_other_cannot_edit_lead(self):
        """Non-owner gets 404 on another user's lead edit page.
        get_queryset() in LeadUpdateView enforces the same restriction."""
        self._login(self.other)
        response = self.client.get(f'/leads/{self.lead.pk}/edit/')
        self.assertEqual(response.status_code, 404)

    def test_other_cannot_delete_lead(self):
        """Non-owner gets 404 on another user's lead delete page."""
        self._login(self.other)
        response = self.client.get(f'/leads/{self.lead.pk}/delete/')
        self.assertEqual(response.status_code, 404)

    def test_other_cannot_change_lead_status(self):
        """Non-owner gets 404 when trying to change another user's lead status.
        The lead status remains unchanged in the database."""
        self._login(self.other)
        response = self.client.post(f'/leads/{self.lead.pk}/status/contacted/')
        self.assertEqual(response.status_code, 404)
        self.lead.refresh_from_db()
        self.assertEqual(self.lead.status, 'new')  # confirmed unchanged

    def test_other_cannot_add_activity_to_lead(self):
        """Non-owner gets 404 when trying to add an activity to another user's lead.
        ActivityCreateView uses _user_lead_qs to verify ownership before saving."""
        self._login(self.other)
        response = self.client.post(
            f'/leads/{self.lead.pk}/activities/create/',
            {'activity_type': 'email', 'description': 'Spam'},
        )
        self.assertEqual(response.status_code, 404)

    def test_other_cannot_complete_activity_on_lead(self):
        """Non-owner gets 404 when trying to complete an activity on another user's lead.
        ActivityCompleteView uses lead__in=_user_lead_qs() to scope the lookup."""
        self._login(self.other)
        response = self.client.post(f'/activities/{self.activity.pk}/complete/')
        self.assertEqual(response.status_code, 404)
        self.activity.refresh_from_db()
        self.assertFalse(self.activity.completed)  # confirmed unchanged

    # ── Superuser — allowed on all leads ──────────────────────

    def test_superuser_can_view_lead_detail(self):
        """Superuser can view any lead's detail page.
        _user_lead_qs returns Lead.objects.all() for superusers."""
        self._login(self.superuser)
        response = self.client.get(f'/leads/{self.lead.pk}/')
        self.assertEqual(response.status_code, 200)

    def test_superuser_can_edit_lead(self):
        """Superuser can open any lead's edit page"""
        self._login(self.superuser)
        response = self.client.get(f'/leads/{self.lead.pk}/edit/')
        self.assertEqual(response.status_code, 200)

    def test_superuser_can_delete_lead(self):
        """Superuser can open any lead's delete confirmation page"""
        self._login(self.superuser)
        response = self.client.get(f'/leads/{self.lead.pk}/delete/')
        self.assertEqual(response.status_code, 200)

    def test_superuser_can_change_lead_status(self):
        """Superuser can change status on any lead — confirms full pipeline access"""
        self._login(self.superuser)
        self.client.post(f'/leads/{self.lead.pk}/status/contacted/')
        self.lead.refresh_from_db()
        self.assertEqual(self.lead.status, 'contacted')

    def test_superuser_can_complete_activity(self):
        """Superuser can complete an activity on any lead"""
        self._login(self.superuser)
        self.client.post(f'/activities/{self.activity.pk}/complete/')
        self.activity.refresh_from_db()
        self.assertTrue(self.activity.completed)

    def test_other_cannot_see_lead_via_customer_detail(self):
        """A regular user visiting a customer detail page must NOT see leads
        assigned to other users. customer_leads in the view is filtered by
        _user_lead_qs so only the owner's leads appear."""
        self._login(self.other)
        response = self.client.get(f'/customers/{self.customer.pk}/')
        # The page itself loads fine (customers are shared)
        self.assertEqual(response.status_code, 200)
        # But the lead scoped to 'owner' must not appear in the context
        self.assertNotIn(self.lead, response.context['customer_leads'])

    def test_owner_can_see_own_lead_via_customer_detail(self):
        """The owner visiting the same customer detail page CAN see their lead."""
        self._login(self.owner)
        response = self.client.get(f'/customers/{self.customer.pk}/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.lead, response.context['customer_leads'])
