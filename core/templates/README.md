# Nexus Bank — Django Templates

## File Structure

```
banking_templates/
├── templates/
│   ├── base.html                         ← Sidebar + topbar layout (all authenticated pages)
│   └── account/
│       ├── login.html                    ← Login page (standalone)
│       ├── signup.html                   ← 3-step registration (standalone)
│       ├── forgot_pin.html               ← PIN reminder (standalone)
│       ├── dashboard.html                ← Main dashboard with chart
│       ├── transactions.html             ← Transaction history with filters + pagination
│       ├── transfer.html                 ← Transfer form + beneficiary panel
│       ├── add_beneficiary.html          ← Add new beneficiary
│       ├── cards.html                    ← Card viewer
│       └── profile.html                 ← Profile editor + PIN change
├── views.py                              ← All view logic
└── urls.py                               ← URL patterns
```

---

## Django Setup

### 1. Add to `settings.py`

```python
LOGIN_URL = '/login/'
LOGIN_REDIRECT_URL = '/dashboard/'
LOGOUT_REDIRECT_URL = '/login/'

AUTH_USER_MODEL = 'account.Account'  # your app name

TEMPLATES = [{
    ...
    'DIRS': [BASE_DIR / 'templates'],
    'APP_DIRS': True,
    ...
}]
```

### 2. Connect `urls.py` in your project's main `urls.py`

```python
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('account.urls')),   # or whatever your app is named
]
```

### 3. Copy templates into your app

Place all files from `templates/` into your Django app's `templates/` folder, matching the path structure shown above.

### 4. Copy views and urls

Replace or merge `views.py` and `urls.py` into your app.

---

## Views Context Reference

| View | Template | Key context variables |
|------|----------|-----------------------|
| `dashboard_view` | dashboard.html | `balance`, `recent_transactions`, `card`, `hour` |
| `transactions_view` | transactions.html | `transactions` (paginated), `total_credits`, `total_debits`, `pending_count` |
| `transfer_view` | transfer.html | `balance`, `beneficiaries`, `recent_transfers` |
| `cards_view` | cards.html | `cards` |
| `profile_view` | profile.html | `security_codes` |

---

## Design System

- **Font**: Syne (headings) + DM Sans (body)
- **Theme**: Dark — `#0a0c10` background, `#a8ff57` accent
- **Components**: `.nx-card`, `.nx-input`, `.nx-label`, `.btn-accent`, `.btn-ghost`, `.pill`, `.nx-table`
- **Animations**: `.fade-up`, `.delay-1` → `.delay-4` (staggered entry)

---

## What Admins Control (Not Users)

- ✅ Deposits — done via Django admin `DepositAdmin`
- ✅ Transfer approval/rejection — `TransferAdmin`
- ✅ Card issuance — `Card` model in admin
- ✅ Security codes (COT, TAX, IMF) — auto-generated on account creation
- ✅ Account balance — managed via `AccountBalance` in admin
