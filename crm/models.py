from django.db import models
from django.contrib.auth.models import User


# ─────────────────────────────────────────────────────────────
# Customer Model
# Represents a real-world business contact or client.
# A Customer is NOT a system user — they don't log in.
# They are the person/company that a salesperson is trying to sell to.
# ─────────────────────────────────────────────────────────────

class Customer(models.Model):
    name       = models.CharField(max_length=200)
    email      = models.EmailField(unique=True)   # unique=True prevents duplicate customers by email
    phone      = models.CharField(max_length=20, blank=True)
    company    = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)  # auto-set on creation, never changes

    def __str__(self):
        # Controls how this object is displayed in the admin panel and dropdowns
        return self.name


# ─────────────────────────────────────────────────────────────
# Lead Model
# A Lead is a sales opportunity linked to a Customer.
# It moves through a defined pipeline: New → Contacted → Qualified → Won or Lost.
# Each Lead is assigned to one salesperson (User).
# ─────────────────────────────────────────────────────────────

class Lead(models.Model):

    # The allowed status values shown in forms and the admin panel
    STATUS_CHOICES = [
        ('new',       'New'),
        ('contacted', 'Contacted'),
        ('qualified', 'Qualified'),
        ('won',       'Won'),
        ('lost',      'Lost'),
    ]

    # VALID_TRANSITIONS defines the pipeline rules.
    # Only these moves are allowed — this prevents salespeople from
    # jumping straight from New to Won, or re-opening a closed deal.
    # 'won' and 'lost' are final states — no transitions out.
    VALID_TRANSITIONS = {
        'new':       ['contacted', 'lost'],
        'contacted': ['qualified', 'lost'],
        'qualified': ['won',       'lost'],
        'won':       [],   # final — no further moves allowed
        'lost':      [],   # final — no further moves allowed
    }

    title       = models.CharField(max_length=300)
    description = models.TextField(blank=True)
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    priority    = models.IntegerField(default=1, choices=[(i, i) for i in range(1, 6)])

    # ForeignKey to Customer: every Lead belongs to one Customer.
    # on_delete=CASCADE means if the Customer is deleted, all their Leads are deleted too.
    # related_name='leads' lets us access customer.leads.all() in templates and views.
    customer    = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='leads')

    # ForeignKey to User: the salesperson responsible for this lead.
    # null=True / blank=True means a lead can exist without being assigned yet.
    # on_delete=SET_NULL means deleting a user doesn't delete their leads — just unassigns them.
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='leads')

    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)  # auto-updated every time the lead is saved

    def __str__(self):
        return self.title

    def can_transition_to(self, new_status):
        # Checks if the requested status change is allowed by the pipeline rules above.
        # Called in LeadStatusChangeView before saving — prevents invalid transitions.
        # Example: can_transition_to('won') returns False if current status is 'new'.
        return new_status in self.VALID_TRANSITIONS.get(self.status, [])


# ─────────────────────────────────────────────────────────────
# Activity Model
# An Activity is a log entry (call, email, meeting, note) on a Lead.
# Every interaction with a lead is recorded here so the team
# can see the full history of what happened with that deal.
# ─────────────────────────────────────────────────────────────

class Activity(models.Model):

    TYPE_CHOICES = [
        ('call',    'Call'),
        ('email',   'Email'),
        ('meeting', 'Meeting'),
        ('note',    'Note'),
    ]

    activity_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    description   = models.TextField()
    date          = models.DateTimeField(auto_now_add=True)  # auto-set when the activity is logged
    completed     = models.BooleanField(default=False)       # can be marked Done later

    # ForeignKey to Lead: each activity belongs to one lead.
    # CASCADE means deleting a lead deletes all its activities too.
    lead          = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name='activities')

    # ForeignKey to User: which salesperson logged this activity.
    # SET_NULL means activities are kept even if the user is deleted.
    created_by    = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='activities')

    def __str__(self):
        return f"{self.activity_type} - {self.lead.title}"
