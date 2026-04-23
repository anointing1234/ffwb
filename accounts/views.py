from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required,user_passes_test
from django.core.paginator import Paginator
from django.db.models import Sum, Q
from django.utils import timezone
from django.db import transaction
from django.contrib.auth.hashers import check_password, make_password
from .models import (
    Account, AccountBalance, Transaction,
    Beneficiary, Transfer, Card, Deposit
)
import uuid
from django.contrib.auth import authenticate, login, logout
from datetime import date, timedelta
import uuid
from decimal import Decimal
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
import logging
logger = logging.getLogger(__name__)




def home_page(request):
    return render(request, 'home_page/index.html')

def contact_us(request):
    return render(request, 'home_page/Contact-Us.html')

def Branch_location(request):
    return render(request, 'home_page/Branch-Locations.html')

def Mortgage_Team(request):
    return render(request, 'home_page/Mortgage-Team.html')

def Our_Legacy(request):
    return render(request, 'home_page/Our-Legacy.html')

def Checking(request):
    return render(request, 'home_page/Checking.html')

def Savings(request):
    return render(request, 'home_page/Savings.html')

def Catastrophe_Savings(request):
    return render(request, 'home_page/Catastrophe-Savings.html')

def cd_ira(request):
    return render(request, 'home_page/CD-IRA.html')

def Business_Checking(request):
    return render(request, 'home_page/Business-Checking.html')

def Rates(request):
    return render(request, 'home_page/Rates.html')

def Construction(request):
    return render(request, 'home_page/Construction.html')

def Mortgage_Loans(request):
    return render(request, 'home_page/Mortgage-Loans.html')

def Calculators(request):
    return render(request, 'home_page/Calculators.html')

def Online_Services(request):
    return render(request, 'home_page/Online-Services.html')

def Card_Services(request):
    return render(request, 'home_page/Card-Services.html')

def Additional_Services(request):
    return render(request, 'home_page/Additional-Services.html')

def We_Care(request):
    return render(request, 'home_page/We-Care.html')

def Online_Education(request):
    return render(request, 'home_page/Online-Education.html')

def Security(request):
    return render(request, 'home_page/Security.html')

def Credit_Cards(request):
    return render(request, 'home_page/Credit-Cards.html')


def home_buying(request):
    return render(request, 'home_page/Home-Buying.html')

def Refinance_Equity(request):
    return render(request,'home_page/Refinance-Equity copy.html')


def login_view(request):
    pass


def signup_view(request):
    pass







# ── Auth views ────────────────────────────────────────────────────────────────

def login_view(request):
    """Login with email + PIN."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        email     = request.POST.get('email', '').strip().lower()
        login_pin = request.POST.get('login_pin', '').strip()
        remember  = request.POST.get('remember')

        try:
            user = Account.objects.get(email=email)
        except Account.DoesNotExist:
            messages.error(request, 'No account found with that email address.')
            return render(request, 'account/login.html')

        if user.status in ('disabled', 'blocked'):
            messages.error(request, f'Your account is {user.status}. Please contact support.')
            return render(request, 'account/login.html')

        if not user.check_login_pin(login_pin):
            messages.error(request, 'Incorrect PIN. Please try again.')
            return render(request, 'account/login.html')

        # Manual session login (no django.contrib.auth backend needed for PIN)
        from django.contrib.auth import login
        user.backend = 'django.contrib.auth.backends.ModelBackend'
        login(request, user)

        if not remember:
            request.session.set_expiry(0)

        return redirect('dashboard')

    return render(request, 'account/login.html')


def signup_view(request):
    """Multi-step account registration."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        first_name   = request.POST.get('first_name', '').strip()
        last_name    = request.POST.get('last_name', '').strip()
        email        = request.POST.get('email', '').strip().lower()
        phone_number = request.POST.get('phone_number', '').strip()
        gender       = request.POST.get('gender', '')
        country      = request.POST.get('country', '').strip()
        city         = request.POST.get('city', '').strip()
        account_type = request.POST.get('account_type', 'savings')

        errors = {}
        if not first_name: errors['first_name'] = ['First name is required.']
        if not last_name:  errors['last_name']  = ['Last name is required.']
        if not email:      errors['email']      = ['Email is required.']

        if Account.objects.filter(email=email).exists():
            errors['email'] = ['An account with this email already exists.']

        if errors:
            messages.error(request, 'Please correct the errors below.')
            return render(request, 'account/signup.html', {'form': type('F', (), errors)()})

        # Create user
        user = Account.objects.create_user(
            email=email,
            first_name=first_name,
            last_name=last_name,
            phone_number=phone_number,
            gender=gender,
            country=country,
            city=city,
            account_type=account_type,
        )

        # Create balance record
        AccountBalance.objects.create(account=user)

        messages.success(
            request,
            f'Account created! Your login PIN is {user.raw_login_pin} — please save it securely.'
        )
        return redirect('login')

    return render(request, 'account/signup.html', {'form': {}})


def logout_view(request):
    logout(request)
    return redirect('login')


# ── App views ─────────────────────────────────────────────────────────────────

# @login_required
def dashboard_view(request):
    user = request.user
    balance = AccountBalance.objects.filter(account=user).first()
    recent_transactions = Transaction.objects.filter(user=user).order_by('-transaction_date')[:6]
    card = Card.objects.filter(user=user, status='active').first()

    hour = timezone.localtime().hour

    return render(request, 'account/dashboard.html', {
        'balance': balance,
        'recent_transactions': recent_transactions,
        'card': card,
        'hour': hour,
    })


@login_required
def transactions_view(request):
    user = request.user
    qs = Transaction.objects.filter(user=user).order_by('-transaction_date')

    # Filters
    txn_type = request.GET.get('type', '')
    status   = request.GET.get('status', '')
    date_from = request.GET.get('date_from', '')
    date_to   = request.GET.get('date_to', '')

    if txn_type:
        qs = qs.filter(transaction_type=txn_type)
    if status:
        qs = qs.filter(status=status)
    if date_from:
        qs = qs.filter(transaction_date__date__gte=date_from)
    if date_to:
        qs = qs.filter(transaction_date__date__lte=date_to)

    # Stats
    total_credits = qs.filter(transaction_type='deposit', status='completed').aggregate(s=Sum('amount'))['s'] or 0
    total_debits  = qs.filter(transaction_type__in=['transfer','payment','withdrawal'], status='completed').aggregate(s=Sum('amount'))['s'] or 0
    pending_count = qs.filter(status='pending').count()

    # Pagination
    paginator = Paginator(qs, 15)
    page = request.GET.get('page', 1)
    transactions = paginator.get_page(page)

    return render(request, 'account/transactions.html', {
        'transactions': transactions,
        'total_credits': total_credits,
        'total_debits': total_debits,
        'pending_count': pending_count,
    })


@login_required
def transfer_view(request):
    user = request.user
    balance = AccountBalance.objects.filter(account=user).first()
    beneficiaries = Beneficiary.objects.filter(user=user).order_by('full_name')
    recent_transfers = Transfer.objects.filter(user=user).select_related('beneficiary').order_by('-date')[:5]

    if request.method == 'POST':
        beneficiary_id  = request.POST.get('beneficiary')
        amount_str      = request.POST.get('amount', '0')
        balance_type    = request.POST.get('balance', 'Checking_Account')
        reason          = request.POST.get('reason', '')
        transaction_pin = request.POST.get('transaction_pin', '')
        transfer_type   = request.POST.get('transfer_type', 'local')

        context = {
            'balance': balance,
            'beneficiaries': beneficiaries,
            'recent_transfers': recent_transfers,
        }

        # Validate PIN
        if not user.check_transaction_pin(transaction_pin):
            messages.error(request, 'Incorrect transaction PIN.')
            return render(request, 'account/transfer.html', context)

        # Validate beneficiary
        try:
            beneficiary = Beneficiary.objects.get(id=beneficiary_id, user=user)
        except Beneficiary.DoesNotExist:
            messages.error(request, 'Please select a valid beneficiary.')
            return render(request, 'account/transfer.html', context)

        # Validate amount
        try:
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError
        except (ValueError, TypeError):
            messages.error(request, 'Please enter a valid amount.')
            return render(request, 'account/transfer.html', context)

        # Check funds
        balance_map = {
            'Checking_Account': float(balance.checking_balance),
            'GBP_Account':      float(balance.gbp),
            'EUR_Account':      float(balance.eur),
        }
        available = balance_map.get(balance_type, 0)
        if amount > available:
            messages.error(request, 'Insufficient funds in the selected account.')
            return render(request, 'account/transfer.html', context)

        # ✅ Deduct balance BEFORE creating the transfer
        if balance_type == 'Checking_Account':
            balance.checking_balance = float(balance.checking_balance) - amount
        elif balance_type == 'GBP_Account':
            balance.gbp = float(balance.gbp) - amount
        elif balance_type == 'EUR_Account':
            balance.eur = float(balance.eur) - amount
        balance.save()

        # Create transfer
        reference = f"TXN-{uuid.uuid4().hex[:10].upper()}"
        transfer = Transfer.objects.create(
            user=user,
            beneficiary=beneficiary,
            amount=amount,
            balance=balance_type,
            reference=reference,
            reason=reason,
            region=transfer_type,
            status='completed',
        )

        # Create transaction record
        Transaction.objects.create(
            user=user,
            amount=amount,
            transaction_type='transfer',
            description=reason or f'Transfer to {beneficiary.full_name}',
            status='completed',
            reference=reference,
            institution=beneficiary.bank_name,
            from_account=balance_type.replace('_', ' '),
            to_account=f'{beneficiary.full_name} - {beneficiary.account_number}',
        )

        # Send receipt email
        receipt_context = {
            'user': user,
            'transfer': transfer,
            'beneficiary': beneficiary,
            'amount': amount,
            'reference': reference,
            'transfer_type': transfer_type,
            'balance_type': balance_type.replace('_', ' '),
        }
        html_message = render_to_string('account/email_receipt.html', receipt_context)
        plain_message = strip_tags(html_message)

        # ✅ Wrap email in try/except so a failure never breaks the transfer flow
        try:
            send_mail(
                subject=f'Transfer Receipt — {reference}',
                message=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                html_message=html_message,
                fail_silently=False,
            )
        except Exception as e:
            logger.error(f"Receipt email failed for {reference} ({user.email}): {e}")

        return redirect('transfer_receipt', reference=reference)

    return render(request, 'account/transfer.html', {
        'balance': balance,
        'beneficiaries': beneficiaries,
        'recent_transfers': recent_transfers,
    })

@login_required
def transfer_receipt_view(request, reference):
    transfer = get_object_or_404(Transfer, reference=reference, user=request.user)
    return render(request, 'account/transfer_receipt.html', {
        'transfer': transfer,
        'beneficiary': transfer.beneficiary,
        'user': request.user,
    })


@login_required
def add_beneficiary_view(request):
    if request.method == 'POST':
        full_name  = request.POST.get('full_name', '').strip()
        acc_num    = request.POST.get('account_number', '').strip()
        bank_name  = request.POST.get('bank_name', '').strip()
        swift      = request.POST.get('swift_code', '').strip()
        routing    = request.POST.get('routing_transit_number', '').strip()
        bank_addr  = request.POST.get('bank_address', '').strip()

        if not full_name or not acc_num or not bank_name:
            messages.error(request, 'Full name, account number, and bank name are required.')
        else:
            Beneficiary.objects.create(
                user=request.user,
                full_name=full_name,
                account_number=acc_num,
                bank_name=bank_name,
                swift_code=swift or None,
                routing_transit_number=routing or None,
                bank_address=bank_addr or None,
            )
            messages.success(request, f'{full_name} added as a beneficiary.')
            return redirect('transfer')

    return render(request, 'account/add_beneficiary.html')


@login_required
def cards_view(request):
    cards = Card.objects.filter(user=request.user)
    return render(request, 'account/cards.html', {'cards': cards})


@login_required
def profile_view(request):
    user = request.user
    security_codes = [
        ('COT Code', user.cot_code),
        ('Tax Code', user.tax_code),
        ('IMF Code', user.imf_code),
    ]

    if request.method == 'POST':
        form_type = request.POST.get('form_type')

        if form_type == 'profile':
            user.first_name   = request.POST.get('first_name', user.first_name).strip()
            user.last_name    = request.POST.get('last_name', user.last_name).strip()
            user.phone_number = request.POST.get('phone_number', user.phone_number).strip()
            user.country      = request.POST.get('country', user.country).strip()
            user.city         = request.POST.get('city', user.city).strip()
            if 'profile_pic' in request.FILES:
                user.profile_pic = request.FILES['profile_pic']
            user.save()
            messages.success(request, 'Profile updated successfully.')

        elif form_type == 'change_pin':
            current_pin = request.POST.get('current_pin', '')
            new_pin     = request.POST.get('new_pin', '')
            confirm_pin = request.POST.get('confirm_pin', '')

            if not user.check_transaction_pin(current_pin):
                messages.error(request, 'Current PIN is incorrect.')
            elif new_pin != confirm_pin:
                messages.error(request, 'New PINs do not match.')
            elif len(new_pin) != 4 or not new_pin.isdigit():
                messages.error(request, 'PIN must be exactly 4 digits.')
            else:
                user.transaction_pin = make_password(new_pin)
                user.raw_transaction_pin = new_pin
                user.save()
                messages.success(request, 'Transaction PIN updated successfully.')

        return redirect('profile')

    return render(request, 'account/profile.html', {
        'security_codes': security_codes,
    })


def forgot_pin_view(request):
    """Simple PIN reminder via email (placeholder)."""
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        try:
            user = Account.objects.get(email=email)
            # TODO: send email with user.raw_login_pin
            messages.success(request, 'If this email is registered, your PIN reminder has been sent.')
        except Account.DoesNotExist:
            messages.success(request, 'If this email is registered, your PIN reminder has been sent.')
        return redirect('login')
    return render(request, 'account/forgot_pin.html')






    
# ─────────────────────────────────────────────
# Guard: staff only
# ─────────────────────────────────────────────
def is_admin(user):
    return user.is_authenticated and user.is_staff
 
 
# ─────────────────────────────────────────────
# LOGIN / LOGOUT
# ─────────────────────────────────────────────
def admin_login_view(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('admin_dashboard')
 
    if request.method == 'POST':
        email    = request.POST.get('username')   # field name kept as 'username'
        password = request.POST.get('password')
        user = authenticate(request, username=email, password=password)
 
        if user and user.is_staff:
            login(request, user)
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'Invalid credentials or insufficient permissions.')
            return render(request, 'admin_login.html', {'form': {'errors': True}})
 
    return render(request, 'admin_login.html', {})
 
 
@login_required(login_url='admin_login')
@user_passes_test(is_admin, login_url='admin_login')
def admin_logout_view(request):
    logout(request)
    return redirect('admin_login')
 
 
# ─────────────────────────────────────────────
# DASHBOARD
# ─────────────────────────────────────────────
@login_required(login_url='admin_login')
@user_passes_test(is_admin, login_url='admin_login')
def admin_dashboard_view(request):
    users        = Account.objects.filter(is_staff=False).order_by('-date_joined')
    transactions = Transaction.objects.select_related('user').order_by('-transaction_date')[:20]
    deposits_qs  = Deposit.objects.select_related('user')
 
    pending_dep_list = deposits_qs.filter(status='pending').order_by('-date')[:5]
    total_dep_vol    = deposits_qs.filter(status='completed').values_list('amount', flat=True)
    total_dep_vol    = sum(total_dep_vol) if total_dep_vol else Decimal('0.00')
 
    context = {
        'recent_users':        users[:10],
        'all_users':           users,          # for the deposit dropdown
        'recent_transactions': transactions,
        'pending_deposit_list': pending_dep_list,
 
        # Stats
        'total_users':         users.count(),
        'active_users':        users.filter(status='active').count(),
        'total_deposits':      deposits_qs.filter(status='completed').count(),
        'total_deposit_volume': total_dep_vol,
        'pending_deposits':    deposits_qs.filter(status='pending').count(),
        'total_transfers':     Transfer.objects.count(),
        'pending_transfers':   Transfer.objects.filter(status='pending').count(),
    }
    return render(request, 'admin_dashboard.html', context)
 
 
 # ─────────────────────────────────────────────
# CREATE USER  (with auto balance + card)
# ─────────────────────────────────────────────
@login_required(login_url='admin_login')
@user_passes_test(is_admin, login_url='admin_login')
def admin_create_user_view(request):
    if request.method != 'POST':
        return redirect('admin_dashboard')

    first_name   = request.POST.get('first_name', '').strip()
    last_name    = request.POST.get('last_name',  '').strip()
    email        = request.POST.get('email',       '').strip().lower()
    phone        = request.POST.get('phone_number', '').strip()
    gender       = request.POST.get('gender', '')
    account_type = request.POST.get('account_type', 'savings')
    country      = request.POST.get('country', '').strip()
    city         = request.POST.get('city',    '').strip()
    card_vendor  = request.POST.get('card_vendor', 'visa')
    card_type    = request.POST.get('card_type',   'debit')
    profile_pic  = request.FILES.get('profile_pic')          # ← NEW

    if Account.objects.filter(email=email).exists():
        messages.error(request, f'A user with email "{email}" already exists.')
        return redirect('admin_dashboard')

    with transaction.atomic():
        # 1. Create user
        user = Account(
            email        = email,
            first_name   = first_name,
            last_name    = last_name,
            phone_number = phone,
            gender       = gender,
            account_type = account_type,
            country      = country,
            city         = city,
        )
        # Generate username
        base = email.split('@')[0][:5]
        user.username = f"{base}{str(uuid.uuid4().int)[:4]}"

        # Auto-PINs are handled by model.save()
        user.set_unusable_password()
        user.save()

        # 2. Attach profile picture after first save (so the PK exists for the upload path)
        if profile_pic:                                       # ← NEW
            user.profile_pic = profile_pic                   # ← NEW
            user.save(update_fields=['profile_pic'])          # ← NEW

        # 3. Create balance record
        AccountBalance.objects.get_or_create(account=user)

        # 4. Create card
        card_account_number = ''.join([str(uuid.uuid4().int)[:4] for _ in range(4)])
        Card.objects.create(
            user        = user,
            vendor      = card_vendor,
            card_type   = card_type,
            account     = card_account_number,
            status      = 'active',
            expiry_date = date.today() + timedelta(days=730),
        )

    messages.success(
        request,
        f'✅ User "{first_name} {last_name}" created. '
        f'Login PIN: {user.raw_login_pin} | '
        f'Transaction PIN: {user.raw_transaction_pin}'
    )
    return redirect('admin_dashboard')

 
# ─────────────────────────────────────────────
# QUICK DEPOSIT  (creates Deposit + Transaction)
# ─────────────────────────────────────────────
@login_required(login_url='admin_login')
@user_passes_test(is_admin, login_url='admin_login')
def admin_quick_deposit_view(request):
    if request.method != 'POST':
        return redirect('admin_dashboard')
 
    user_id  = request.POST.get('user_id')
    amount   = request.POST.get('amount')
    account  = request.POST.get('account', 'Checking_Account')
    network  = request.POST.get('network', '').strip() or 'Admin Deposit'
 
    target_user = get_object_or_404(Account, pk=user_id)
 
    try:
        amount = Decimal(str(amount))
        if amount <= 0:
            raise ValueError
    except (ValueError, Exception):
        messages.error(request, 'Invalid deposit amount.')
        return redirect('admin_dashboard')
 
    BALANCE_FIELD_MAP = {
        'Checking_Account': 'checking_balance',
        'GBP_Account':      'gbp',
        'EUR_Account':      'eur',
    }
    balance_field = BALANCE_FIELD_MAP.get(account)
    if not balance_field:
        messages.error(request, 'Invalid account type selected.')
        return redirect('admin_dashboard')
 
    with transaction.atomic():
        balance, _ = AccountBalance.objects.get_or_create(account=target_user)
 
        # Update the relevant balance
        current = getattr(balance, balance_field, Decimal('0.00'))
        setattr(balance, balance_field, current + amount)
        balance.total_credits += amount
        balance.save()
 
        # Create Deposit record
        ref = str(uuid.uuid4())
        dep = Deposit.objects.create(
            user    = target_user,
            amount  = amount,
            TNX     = ref,
            network = network,
            account = account,
            status  = 'completed',
            date    = timezone.now(),
        )
 
        # Create Transaction record
        Transaction.objects.create(
            user             = target_user,
            amount           = amount,
            transaction_type = 'deposit',
            description      = f'Admin deposit to {account.replace("_"," ")} via {network}',
            status           = 'completed',
            reference        = ref,
            institution      = 'admin',
            to_account       = account,
            from_account     = 'ADMIN',
            transaction_date = timezone.now(),
        )
 
    messages.success(
        request,
        f'✅ ${amount} deposited to {target_user.first_name} {target_user.last_name}\'s '
        f'{account.replace("_"," ")} successfully.'
    )
    return redirect('admin_dashboard')
 
 
# ─────────────────────────────────────────────
# STUB VIEWS  (add your own logic as needed)
# ─────────────────────────────────────────────
@login_required(login_url='admin_login')
@user_passes_test(is_admin, login_url='admin_login')
def admin_users_view(request):
    users = Account.objects.filter(is_staff=False).order_by('-date_joined')
    return render(request, 'admin_users.html', {'users': users})
 
 
@login_required(login_url='admin_login')
@user_passes_test(is_admin, login_url='admin_login')
def admin_deposits_view(request):
    deposits = Deposit.objects.select_related('user').order_by('-date')
    return render(request, 'admin_deposits.html', {'deposits': deposits})
 
 
@login_required(login_url='admin_login')
@user_passes_test(is_admin, login_url='admin_login')
def admin_transfers_view(request):
    transfers = Transfer.objects.select_related('user', 'beneficiary').order_by('-date')
    return render(request, 'admin_transfers.html', {'transfers': transfers})
 
 
@login_required(login_url='admin_login')
@user_passes_test(is_admin, login_url='admin_login')
def admin_transactions_view(request):
    txns = Transaction.objects.select_related('user').order_by('-transaction_date')
    return render(request, 'admin_transactions.html', {'transactions': txns})
 
 
@login_required(login_url='admin_login')
@user_passes_test(is_admin, login_url='admin_login')
def admin_cards_view(request):
    cards = Card.objects.select_related('user').order_by('-expiry_date')
    return render(request, 'admin_cards.html', {'cards': cards})
 
 
@login_required(login_url='admin_login')
@user_passes_test(is_admin, login_url='admin_login')
def admin_gateways_view(request):
    from .models import PaymentGateway
    gateways = PaymentGateway.objects.all()
    return render(request, 'admin_gateways.html', {'gateways': gateways})
 
 
@login_required(login_url='admin_login')
@user_passes_test(is_admin, login_url='admin_login')
def admin_user_detail_view(request, pk):
    user = get_object_or_404(Account, pk=pk)
    balance = AccountBalance.objects.filter(account=user).first()
    transactions = Transaction.objects.filter(user=user).order_by('-transaction_date')[:20]
    cards = Card.objects.filter(user=user)
    return render(request, 'admin_user_detail.html', {
        'viewed_user': user,
        'balance': balance,
        'transactions': transactions,
        'cards': cards,
    })
 
 
@login_required(login_url='admin_login')
@user_passes_test(is_admin, login_url='admin_login')
def admin_edit_user_view(request, pk):
    user = get_object_or_404(Account, pk=pk)
    if request.method == 'POST':
        user.first_name   = request.POST.get('first_name', user.first_name)
        user.last_name    = request.POST.get('last_name',  user.last_name)
        user.phone_number = request.POST.get('phone_number', user.phone_number)
        user.country      = request.POST.get('country', user.country)
        user.city         = request.POST.get('city',    user.city)
        user.status       = request.POST.get('status',  user.status)
        user.account_type = request.POST.get('account_type', user.account_type)

        # ── Handle profile picture upload ──
        if 'profile_pic' in request.FILES:
            user.profile_pic = request.FILES['profile_pic']

        user.save()
        messages.success(request, f'User {user.email} updated.')
        return redirect('admin_user_detail', pk=pk)
    return render(request, 'admin_edit_user.html', {'viewed_user': user})


 
@login_required(login_url='admin_login')
@user_passes_test(is_admin, login_url='admin_login')
def admin_delete_user_view(request, pk):
    user = get_object_or_404(Account, pk=pk)
    if request.method == 'POST':
        name = f'{user.first_name} {user.last_name}'
        user.delete()
        messages.success(request, f'User "{name}" deleted.')
        return redirect('admin_dashboard')
    return render(request, 'admin_confirm_delete.html', {'viewed_user': user})