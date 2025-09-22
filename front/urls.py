from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from . import views



urlpatterns = [
    path('',views.home, name='home'),
    path('privacy-policy',views.privacy, name='privacy-policy'),
    path('verify-otp/', views.verify_otp, name='verify-otp'),
    path('upload-designs/', views.upload_designs, name='upload-designs'),
    path('sign-contract/<str:uniqueId>/', views.sign_contract, name='sign-contract'),
    # Payment routes
    path('once-off-payment/<str:uniqueId>/', views.once_off_payment, name='once-off-payment'),
    path('subscription-payment/<str:uniqueId>/', views.subscription_payment, name='subscription-payment'),
    path('initiate-subscription-payment', views.initiate_subscription_payment, name='initiate-subscription-payment'),
    # PayFast ITN (notify)
    path('payfast/notify/', views.payfast_notify, name='payfast_notify'),
    # Optional return/cancel handlers
    path('initiate-success/', views.initiate_success, name='initiate-success'),
    path('initiate-subscription-success/', views.initiate_subscription_success, name='initiate-subscription-success'),
    path('success/', views.payment_success, name='success'),
    path('cancel/', views.payment_cancel, name='cancel'),


    path('subscription-success/', views.subscription_payment_success, name='subscription-success'),


]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)





















##
#
