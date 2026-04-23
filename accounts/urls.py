from django.urls import path,include,re_path
from django.conf import settings
from django.conf.urls.static import static
from . import views
from django.views.static import serve 
from django.conf.urls import handler404, handler500


urlpatterns = [
    path('home/',views.home_page,name='home'),
    path('contact_us/',views.contact_us,name='contact_us'),
    path('Branch_location/',views.Branch_location,name='Branch_location'),
    path('Mortgage_Team/',views.Mortgage_Team,name='Mortgage+Team'),
    path('Our_Legacy/',views.Our_Legacy,name='Our_Legacy'),
    path('Checking/',views.Checking,name='Checking'),
    path('Savings/',views.Savings,name='Savings'),
    path('Catastrophe_Savings/',views.Catastrophe_Savings,name='Catastrophe_Savings'),
    path('cd_ira/',views.cd_ira,name='cd_ira'),
    path('Business_Checking/',views.Business_Checking,name='Business_Checking'),
    path('Rates/',views.Rates,name='Rates'),
    path('Construction/',views.Construction,name='Construction'),
    path('Mortgage_Loans/',views.Mortgage_Loans,name='Mortgage_Loans'),
    path('Mortgage_Team/',views.Mortgage_Team,name='Mortgage_Team'),
    path('Calculators/',views.Calculators,name='Calculators'),
    path('Online_Services/',views.Online_Services,name='Online_Services'),
    path('Card_Services/',views.Card_Services,name='Card_Services'),
    path('Additional_Services/',views.Additional_Services,name='Additional_Services'),
    path('home_buying/',views.home_buying,name='home_buying'),
    path('Refinance_Equity/',views.Refinance_Equity,name='Refinance_Equity'),
    path('We_Care/',views.We_Care,name='We_Care'),
    path('Online_Education/',views.Online_Education,name='Online_Education'),
    path('Credit_Cards/',views.Credit_Cards,name='Credit_Cards'),
    path('Security/',views.Security,name='Security'),







    # ── Auth ──────────────────────────────────────────
    path('login/',      views.login_view,      name='login'),
    path('signup/',     views.signup_view,     name='signup'),
    path('logout/',     views.logout_view,     name='logout'),
    path('forgot-pin/', views.forgot_pin_view, name='forgot_pin'),
 
    # ── Dashboard ─────────────────────────────────────
    path('',             views.dashboard_view, name='dashboard'),
    path('dashboard/',   views.dashboard_view, name='dashboard'),
 
    # ── Transactions ──────────────────────────────────
    path('transactions/', views.transactions_view, name='transactions'),
 
    # ── Transfer ──────────────────────────────────────
    path('transfer/',          views.transfer_view,        name='transfer'),
    path('beneficiaries/add/', views.add_beneficiary_view, name='add_beneficiary'),
 
   path('transfer/receipt/<str:reference>/', views.transfer_receipt_view, name='transfer_receipt'),
   
    # ── Cards ─────────────────────────────────────────
    path('cards/',   views.cards_view,   name='cards'),
 
    # ── Profile ───────────────────────────────────────
    path('profile/', views.profile_view, name='profile'),




    # ── Auth ──
    path('portal/login/', views.admin_login_view,  name='admin_login'),
    path('portal/logout/',views.admin_logout_view, name='admin_logout'),
 
    # ── Dashboard ──
    path('admin_dashboard/',                   views.admin_dashboard_view,   name='admin_dashboard'),
 
    # ── User CRUD ──
    path('portal/users/',             views.admin_users_view,        name='admin_users'),
    path('portal/users/create/',      views.admin_create_user_view,  name='admin_create_user'),
    path('portal/users/<int:pk>/',    views.admin_user_detail_view,  name='admin_user_detail'),
    path('portal/users/<int:pk>/edit/',  views.admin_edit_user_view,   name='admin_edit_user'),
    path('portal/users/<int:pk>/delete/',views.admin_delete_user_view, name='admin_delete_user'),
 
    # ── Finance ──
    path('portal/deposits/',          views.admin_deposits_view,     name='admin_deposits'),
    path('portal/deposits/quick/',    views.admin_quick_deposit_view,name='admin_quick_deposit'),
    path('portal/transfers/',         views.admin_transfers_view,    name='admin_transfers'),
    path('portal/transactions/',      views.admin_transactions_view, name='admin_transactions'),
 
    # ── Cards & Gateways ──
    path('portal/cards/',             views.admin_cards_view,        name='admin_cards'),
    path('portal/gateways/',          views.admin_gateways_view,     name='admin_gateways'),


    re_path(r'^media/(?P<path>.*)$', serve,{'document_root': settings.MEDIA_ROOT}),
    re_path(r'^static/(?P<path>.*)$', serve,{'document_root': settings.STATIC_ROOT}),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


 
 

