from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from crm.models import Customer, Lead, Activity


class Command(BaseCommand):
    help = 'Seed the database with demo users, customers, leads, and activities for testing.'

    def handle(self, *args, **kwargs):

        self.stdout.write('\n--- Seeding Mini CRM demo data ---\n')

        # ── Clear existing data ──────────────────────────────────
        Activity.objects.all().delete()
        Lead.objects.all().delete()
        Customer.objects.all().delete()
        User.objects.filter(username__in=['admin', 'sara', 'mostafa']).delete()
        self.stdout.write('  Cleared old seed data.')

        # ── Users ────────────────────────────────────────────────
        admin = User.objects.create_superuser(
            username='admin',
            password='admin123',
            email='admin@minicrm.com',
        )

        mostafa = User.objects.create_user(
            username='mostafa',
            password='pass1234',
            email='mostafa@minicrm.com',
        )

        sara = User.objects.create_user(
            username='sara',
            password='pass1234',
            email='sara@minicrm.com',
        )

        self.stdout.write('  Created 3 users.')

        # ── Customers ────────────────────────────────────────────
        c1 = Customer.objects.create(
            name='Ahmed Al-Rashid',
            email='ahmed@alrashid.com',
            phone='0501112233',
            company='Al-Rashid Trading',
        )
        c2 = Customer.objects.create(
            name='Nora Khalil',
            email='nora@khalilgroup.com',
            phone='0552223344',
            company='Khalil Group',
        )
        c3 = Customer.objects.create(
            name='Khaled Mansour',
            email='khaled@mansourcorp.sa',
            phone='0533334455',
            company='Mansour Corp',
        )
        c4 = Customer.objects.create(
            name='Layla Hassan',
            email='layla@hassantech.com',
            phone='0544445566',
            company='Hassan Tech',
        )
        c5 = Customer.objects.create(
            name='Omar Al-Farsi',
            email='omar@farsilogistics.ae',
            phone='0555556677',
            company='Farsi Logistics',
        )

        self.stdout.write('  Created 5 customers.')

        # ── Leads ────────────────────────────────────────────────
        l1 = Lead.objects.create(
            title='ERP System Implementation',
            description='Full ERP rollout across 3 branches. Client wants go-live in Q3.',
            status='qualified',
            priority=5,
            customer=c1,
            assigned_to=mostafa,
        )
        l2 = Lead.objects.create(
            title='Annual Support Contract',
            description='Renewal of 2-year support agreement. Decision expected this month.',
            status='contacted',
            priority=3,
            customer=c2,
            assigned_to=sara,
        )
        l3 = Lead.objects.create(
            title='Cloud Migration Project',
            description='Migrate on-premise servers to AWS. Budget approved.',
            status='new',
            priority=4,
            customer=c3,
            assigned_to=mostafa,
        )
        l4 = Lead.objects.create(
            title='Mobile App Development',
            description='Customer-facing mobile app for iOS and Android. Contract signed.',
            status='won',
            priority=5,
            customer=c4,
            assigned_to=sara,
        )
        l5 = Lead.objects.create(
            title='Warehouse Management System',
            description='Budget was cut before signing. May reopen next fiscal year.',
            status='lost',
            priority=2,
            customer=c5,
            assigned_to=mostafa,
        )

        self.stdout.write('  Created 5 leads.')

        # ── Activities ───────────────────────────────────────────
        Activity.objects.create(
            activity_type='call',
            description='Initial discovery call — confirmed budget and timeline for Q3 go-live.',
            lead=l1,
            created_by=mostafa,
            completed=True,
        )
        Activity.objects.create(
            activity_type='email',
            description='Sent detailed proposal with 3 pricing packages. Awaiting response.',
            lead=l2,
            created_by=sara,
            completed=True,
        )
        Activity.objects.create(
            activity_type='meeting',
            description='On-site meeting with IT manager to assess current server setup.',
            lead=l3,
            created_by=mostafa,
            completed=False,
        )
        Activity.objects.create(
            activity_type='note',
            description='Contract signed. Kick-off meeting scheduled for next week.',
            lead=l4,
            created_by=sara,
            completed=True,
        )
        Activity.objects.create(
            activity_type='call',
            description='Follow-up call — client confirmed project is on hold due to budget cuts.',
            lead=l5,
            created_by=mostafa,
            completed=True,
        )

        self.stdout.write('  Created 5 activities.')

        # ── Summary ──────────────────────────────────────────────
        self.stdout.write(self.style.SUCCESS('\n--- Done! Demo data ready. ---\n'))
        self.stdout.write('  Login accounts:\n')
        self.stdout.write('    admin   / admin123  (superuser — sees all leads)\n')
        self.stdout.write('    mostafa / pass1234  (sales rep — sees own leads)\n')
        self.stdout.write('    sara    / pass1234  (sales rep — sees own leads)\n')
        self.stdout.write('\n  Open: http://127.0.0.1:8000/\n')
