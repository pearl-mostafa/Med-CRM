# Mini CRM — Django 5.1

A mid-level CRM (Customer Relationship Management) web application built with Django 5.1.
Designed to help sales teams manage customers, track leads through a pipeline, and log all activities.

Built as part of the **KhairGate Phase 0 Mid-Level Assessment — April 2026**

---

## What This System Does

- A salesperson logs in and sees **only their own leads**
- A superuser/admin can see and manage **all leads across the team**
- Every lead moves through a structured **sales pipeline**
- Every status change is automatically **logged as an activity**
- Managers get a full view via the **Django Admin panel**

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.13 + Django 5.1.15 |
| Database | SQLite (development) |
| Frontend | Django Templates + Custom CSS (no frameworks) |
| Auth | Django built-in authentication |
| Admin | Django Admin (customized) |
| Testing | Django TestCase (33 tests) |

---

## Features

### Customers
- Create, view, edit, delete customers
- Search by name or email
- Each customer shows only the leads visible to the logged-in user

### Leads
- Full CRUD (Create, Read, Update, Delete)
- Status pipeline: **New → Contacted → Qualified → Won / Lost**
- Priority rating (1–5)
- Assigned to a specific salesperson
- Filter by status, customer, or assigned user
- Invalid transitions are blocked (e.g. Won → New is rejected)

### Activities
- Log a call, email, meeting, or note on any lead
- Mark activities as completed
- Every status change auto-creates an activity note (full audit trail)
- Activity history visible on each lead's detail page

### Authentication
- Login / Logout / Register
- All pages protected — unauthenticated users redirected to login
- Django 5 compatible POST logout (not a GET link)

### Access Control
- Regular users see **only leads assigned to them**
- Superusers see **all leads** across all users
- Access enforced on: list, detail, edit, delete, status change, add activity, complete activity, and customer detail page

### Django Admin
- All 3 models registered with `list_display`, `list_filter`, `search_fields`
- Activities shown as inline table inside each Lead page
- Bulk action: **"Mark selected leads as Lost"**

### Dashboard
- Stats scoped to the current user's leads (total, won, lost, new)
- 5 most recent activities
- System introduction with feature overview and quick-action buttons

---

## Data Models

### Customer
| Field | Type | Notes |
|---|---|---|
| name | Text | Required |
| email | Email | Required, unique |
| phone | Text | Optional |
| company | Text | Optional |
| created_at | DateTime | Auto-set on creation |

### Lead
| Field | Type | Notes |
|---|---|---|
| title | Text | Required |
| description | Text | Optional |
| status | Choice | New / Contacted / Qualified / Won / Lost |
| priority | Integer | 1 (low) to 5 (high) |
| customer | FK → Customer | CASCADE delete |
| assigned_to | FK → User | SET_NULL on user delete |
| created_at | DateTime | Auto-set |
| updated_at | DateTime | Auto-updated on save |

### Activity
| Field | Type | Notes |
|---|---|---|
| activity_type | Choice | Call / Email / Meeting / Note |
| description | Text | Required |
| date | DateTime | Auto-set |
| completed | Boolean | Default: False |
| lead | FK → Lead | CASCADE delete |
| created_by | FK → User | SET_NULL on user delete |

---

## Lead Status Workflow

```
New ──► Contacted ──► Qualified ──► Won
 │           │              │
 ▼           ▼              ▼
Lost        Lost           Lost
```

- You can only move **forward** in the pipeline
- **Lost** is available from any active stage
- **Won** and **Lost** are final — no further transitions
- All transitions are validated server-side via `can_transition_to()`
- Every status change is automatically logged as an Activity

---

## Pages & URLs

| URL | Page |
|---|---|
| `/` | Dashboard |
| `/login/` | Login |
| `/logout/` | Logout (POST) |
| `/register/` | Register new user |
| `/admin/` | Django admin panel |
| `/customers/` | Customer list with search |
| `/customers/create/` | Add customer |
| `/customers/<id>/` | Customer detail + their leads |
| `/customers/<id>/edit/` | Edit customer |
| `/customers/<id>/delete/` | Delete customer |
| `/leads/` | Lead list with filters |
| `/leads/create/` | Add lead |
| `/leads/<id>/` | Lead detail + activities + status buttons |
| `/leads/<id>/edit/` | Edit lead |
| `/leads/<id>/delete/` | Delete lead |
| `/leads/<id>/status/<new_status>/` | Change lead status (POST) |
| `/leads/<lead_id>/activities/create/` | Add activity to lead |
| `/activities/<id>/complete/` | Mark activity as done |

---

## Project Structure

```
Med-CRM/
├── MiniCRM/
│   ├── settings.py       # Project settings
│   ├── urls.py           # Root URL configuration
│   └── wsgi.py
├── crm/
│   ├── models.py         # Customer, Lead, Activity models
│   ├── views.py          # All CBV views + access control
│   ├── views_auth.py     # Register view
│   ├── forms.py          # ModelForms
│   ├── urls.py           # App URL patterns
│   ├── admin.py          # Admin customization
│   ├── tests.py          # 33 tests
│   └── templates/crm/   # All HTML templates
├── manage.py
├── requirements.txt
└── README.md
```

---

## How to Run

### 1. Clone the repository
```bash
git clone https://github.com/pearl-mostafa/Med-CRM.git
cd Med-CRM
```

### 2. Create and activate a virtual environment
```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Mac / Linux
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Apply migrations
```bash
python manage.py migrate
```

### 5. Seed demo data (recommended)
```bash
python manage.py seed
```
This creates 3 login accounts, 5 customers, 5 leads, and 5 activities so you can explore the app immediately.

| Account | Password | Role |
|---|---|---|
| admin | admin123 | Superuser — sees all leads |
| mostafa | pass1234 | Sales rep — sees own leads |
| sara | pass1234 | Sales rep — sees own leads |

### 6. Run the development server
```bash
python manage.py runserver
```

### 7. Open in your browser
```
http://127.0.0.1:8000/
```

---

## Run Tests

```bash
python manage.py test crm --verbosity=2
```

Expected: **33 tests, all passing**

### Test Coverage

| Test Group | Count | What It Tests |
|---|---|---|
| Customer Model | 3 | Creation, `__str__`, unique email |
| Lead Model | 6 | Creation, `__str__`, valid/invalid transitions, final states |
| Activity Model | 2 | Creation, `__str__` |
| Auth Views | 4 | Login page, redirect, login flow, dashboard after login |
| Lead Status Change | 3 | Valid change, invalid change, auto-activity log |
| Customer CRUD | 2 | Create via form, list page loads |
| Lead Access Control | 13 | Regular user denied on other's leads, superuser allowed on all |

---

## Git Commit History

| Commit | Description |
|---|---|
| 1 | Add Customer, Lead, Activity models with migrations |
| 2 | Add CRUD views (CBV), forms, URLs, templates, and authentication |
| 3 | Customize Django admin (inline, filters, bulk action) |
| 4 | Access control, POST logout, and 33 passing tests |
| 5 | Full UI redesign, dashboard intro, and code comments |
| 6 | README and requirements.txt |

---

## Developer

**Mostafa Ahmed**
Mid-Level Assessment — KhairGate Phase 0 — April 2026
