from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404
from django.conf import settings
from django.shortcuts import render, redirect
from django.contrib.auth.models import User, auth
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from random import randint
from django.contrib import messages
from django.http import FileResponse, Http404, HttpResponse, JsonResponse
from .functions import *
from .forms import *
from account.models import *
from account.forms import *
from django.utils import timezone
import logging
logger = logging.getLogger(__name__)

#for the pdf
from django.template.loader import render_to_string
from django.http import HttpResponse
from xhtml2pdf import pisa
from django.core.files.base import ContentFile
import os

from io import BytesIO
from pdfrw import PdfReader, PdfWriter

#for payfast
from django.urls import reverse
from django.views.decorators.http import require_http_methods, require_POST
from django.views.decorators.csrf import csrf_exempt
import urllib.parse
import socket

import asyncio
loop = asyncio.new_event_loop()

#For Paystack (legacy) — no longer used for new payments
import hmac
import hashlib
import uuid
import json
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
import requests



def privacy(request):
    context = {}
    return render(request, 'front/privacy-policy.html', context)

def home(request):
    context = {
        'tier1_form': ThreeMonthRentalForm(),
        'tier2_form': PurchaseForm(),
        'tier3_form': SixMonthRentalForm(),
        'tier4_form': TwelveMonthRentalForm(),
    }

    if request.method == 'POST':
        # Check which form was submitted using a hidden input or specific submit button name
        if 'tier1_submit' in request.POST:
            form = ThreeMonthRentalForm(request.POST, request.FILES)
            form_name = 'tier1_form'
        elif 'tier2_submit' in request.POST:
            form = PurchaseForm(request.POST, request.POST)
            form_name = 'tier2_form'
        elif 'tier3_submit' in request.POST:
            form = SixMonthRentalForm(request.POST, request.FILES)
            form_name = 'tier3_form'
        elif 'tier4_submit' in request.POST:
            form = TwelveMonthRentalForm(request.POST, request.FILES)
            form_name = 'tier4_form'
        else:
            messages.error(request, "Invalid form submission.")
            return render(request, 'front/index.html', context)

        context[form_name] = form  # Update the context with the appropriate form

        if form.is_valid():
            # Process form data here
            email = form.cleaned_data['email_address'].replace(' ', '').lower()
            if '@data-backup-store.com' in email:
                messages.error(request, 'Invalid email domain.')
                return render(request, 'front/index.html', context)

            if User.objects.filter(email=email).exists():
                messages.error(request, 'This email already exists, please login or use a different email')
                return render(request, 'front/index.html', context)

            code = randint(100000, 999999)
            request.session['code'] = code
            request.session['user_data'] = form.cleaned_data
            request.session['user_data'].update({'email': email})

            try:
                send_mail(
                    'Verification',
                    f'Good day, \n\nPlease verify your email by entering this code below: \n\n{code} \n\n\nregards, \n\nTrailer Ads Support',
                    settings.DEFAULT_FROM_EMAIL,
                    [email],
                    fail_silently=False,
                )
                messages.success(request, "We have sent a verification code to your email address")
                return redirect('verify-otp')  # Redirect to OTP verification view
            except:
                messages.error(request, 'There was a problem sending the OTP')
                return render(request, 'front/index.html', context)

        else:
            messages.error(request, "Form errors exist.")
            return render(request, 'front/index.html', context)

    return render(request, 'front/index.html', context)



def verify_otp(request):
    context = {}
    account_id = []
    if request.method == 'POST':

        user_otp = request.POST.get('otp')
        user_otpx = request.session['code']
        if int(user_otp) == int(user_otpx):
            user_data = request.session.get('user_data')
            user = User.objects.create(
                username=user_data['email'],
                email=user_data['email'],
                password=make_password(None),
                first_name=user_data['first_name'],
                last_name=user_data['last_name']
            )
            user.save()
            auth.login(request, user)
            account = CompanyAccount.objects.create(
                user = user,
                company_name = user_data['company_name'],
                company_address = user_data['company_address'],
                contact_number = user_data['contact_number'],
                company_registration = user_data['company_registration'],
                user_occupation = user_data['user_occupation']
            )
            account.save()
            request.session['contract_data'] = {
            'contract_type': user_data['contract_type'],
            'contract_amount': user_data['contract_amount'],
            'contract_duration': user_data['contract_duration'],
            }

            messages.success(request, "The Verification was Successful. Now let us proceed with your Application")
            return redirect('upload-designs')
    return render(request, 'front/verify_otp.html', context)



@login_required
def upload_designs(request):
    context = {}
    user = request.user

    try:
        company_account = CompanyAccount.objects.get(user=user)
    except CompanyAccount.DoesNotExist:
        messages.error(request, "Company account not found.")
        return redirect('home')

    user_data = request.session.get('contract_data')
    if not user_data:
        messages.error(request, "No contract data found in session.")
        return redirect('home')

    # Handling the initial loading and PDF generation
    if request.method == 'GET':
        # Retrieve an existing contract or create a new one with session data
        if Contract.objects.filter(company_account=company_account).exists():
            contract = Contract.objects.filter(company_account=company_account).first()
            messages.error(request, 'An incomplete order of this trailer already exists in your profile, please login on to continue with it ')
            return redirect('home')
        else:
            contract = Contract.objects.create(
            company_account=company_account,
            contract_type=user_data['contract_type'],
            contract_amount=user_data['contract_amount'],
            contract_duration=user_data['contract_duration'],
            )
            context['contract'] = contract
            #Update the contract code so that we use it on subscription page
            if contract.contract_type == '3 Month Rental':
                contract.plan_code=settings.PLANA
                contract.save()
            elif contract.contract_type == '6 Month Rental':
                contract.plan_code=settings.PLANB
                contract.save()
            elif contract.contract_type == '12 Month Rental':
                contract.plan_code=settings.PLANC
                contract.save()


        # Generate PDF and save to the model
        html = render_to_string('account/contract_template.html', {'contract': contract})
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'filename="%s_contract.pdf"' % contract.uniqueId

        result = pisa.pisaDocument(src=html, dest=response)
        if not result.err:
            filename = f"{contract.uniqueId}_contract.pdf"
            contract.contract_pdf.save(filename, ContentFile(response.content))
            contract.save()
        else:
            context['error'] = "Failed to generate PDF."

        # Setup the form for file uploads
        upload_form = UploadDesigns()
        context['upload_form'] = upload_form

    # Handling file uploads on POST
    if request.method == 'POST':
        try:
            contract = Contract.objects.get(company_account=company_account)
        except:
            messages.error(request, 'Something went wrong')
            return redirect('home')

        upload_form = UploadDesigns(request.POST, request.FILES)
        if upload_form.is_valid():
            contract.design_side1 = upload_form.cleaned_data['design_side1']
            contract.design_side2 = upload_form.cleaned_data['design_side2']
            contract.design_side3 = upload_form.cleaned_data['design_side3']
            contract.location = upload_form.cleaned_data['location']
            contract.save()
            messages.success(request, "Information and Designs captured successfully.")
            return redirect('sign-contract', uniqueId=uniqueId)
        else:
            context['upload_form'] = upload_form
            messages.error(request, "Upload failed. Please check the form.")
            return redirect('upload-designs')

    return render(request, 'front/upload-designs.html', context)




@login_required
def sign_contract(request, uniqueId):
    context = {}
    user = request.user

    # Retrieve the contract using the uniqueId or return a 404 error if not found
    contract = get_object_or_404(Contract, uniqueId=uniqueId, company_account__user=user)
    context['contract'] = contract

    if request.method == 'POST':
        if 'sign' in request.POST:
            if not contract.signed_contract:  # Check if the contract is not already signed
                contract.signed_contract = True
                contract.date_signed = timezone.localtime(timezone.now())
                contract.save()

                # Generate Signed Contract PDF
                html = render_to_string('account/contract_template.html', {'contract': contract})
                response = HttpResponse(content_type='application/pdf')
                response['Content-Disposition'] = f'attachment; filename="{contract.company_account.company_name}_signed_contract.pdf"'

                result = pisa.pisaDocument(src=html, dest=response)
                if not result.err:
                    filename = f"{contract.company_account.company_name}_contract.pdf"
                    contract.contract_pdf.save(filename, ContentFile(response.content))
                    contract.save()

                    #Send the email with attached contract
                    # loop.run_in_executor(None, send_welcome_email, user, contract)

                    #redirect based on the contract type
                    if contract.contract_type == 'Once Off Trailer Purchase':
                        return redirect('once-off-payment', uniqueId=uniqueId)
                    else:
                        return redirect('subscription-payment', uniqueId=uniqueId)
                    messages.success(request, "Contract has been signed successfully.")
                else:
                    messages.error(request, "Failed to generate PDF.")
            else:
                messages.error(request, "This contract has already been signed.")
        else:
            messages.error(request, "Invalid request.")

    return render(request, 'front/sign-contract.html', context)





#############################Paystack Payment Views#######################################


@login_required
def once_off_payment(request, uniqueId):
    context = {}
    user = request.user
    # Retrieve the contract using the uniqueId or return a 404 error if not found
    contract = get_object_or_404(Contract, uniqueId=uniqueId, company_account__user=user)

    # Build PayFast form payload
    amount_str = f"{float(contract.contract_amount):.2f}"
    host = 'https://www.payfast.co.za/eng/process'
    if getattr(settings, 'SANDBOX_MODE', False):
        host = 'https://sandbox.payfast.co.za/eng/process'

    m_payment_id = contract.uniqueId
    item_name = f"Contract {contract.uniqueId} Once Off"
    item_description = f"{contract.contract_type}"
    pf_data = {
        'merchant_id': settings.PAYFAST_MERCHANT_ID,
        'merchant_key': settings.PAYFAST_MERCHANT_KEY,
        'return_url': settings.PAYFAST_RETURN_URL,
        'cancel_url': settings.PAYFAST_CANCEL_URL,
        'notify_url': settings.PAYFAST_NOTIFY_URL,
        'name_first': request.user.first_name,
        'name_last': request.user.last_name,
        'email_address': request.user.email,
        'm_payment_id': m_payment_id,
        'amount': amount_str,
        'item_name': item_name,
        'item_description': item_description,
    }

    # Generate signature
    def generate_signature(data_dict):
        pairs = []
        for key in sorted(data_dict.keys()):
            value = str(data_dict[key]).strip()
            if value != '':
                pairs.append(f"{key}={urllib.parse.quote_plus(value)}")
        payload = "&".join(pairs)
        passphrase = getattr(settings, 'PAYFAST_PASSPHRASE', None)
        if passphrase:
            payload = f"{payload}&passphrase={urllib.parse.quote_plus(passphrase)}"
        return hashlib.md5(payload.encode('utf-8')).hexdigest()

    pf_signature = generate_signature(pf_data)
    pf_data['signature'] = pf_signature

    context['payfast_host'] = host
    context['pf'] = pf_data
    context['contract'] = contract
    request.session['contract_uniqueId'] = contract.uniqueId

    return render(request, 'front/once-off-payment.html', context)




@login_required
def subscription_payment(request, uniqueId):
    context = {}
    user = request.user
    # Retrieve the contract using the uniqueId or return a 404 error if not found
    contract = get_object_or_404(Contract, uniqueId=uniqueId, company_account__user=user)

    data = {
        'email': user.email,
        'amount': 0,  # Paystack accepts amount in kobo
        'paystack_public_key': settings.PAYSTACK_PUBLIC_KEY
    }
    context['data'] = data
    context['contract'] = contract

    #to be used on the payment success view
    request.session['contract_uniqueId'] = contract.uniqueId

    return render(request, 'front/subscription-payment.html', context)



@login_required
def initiate_subscription_payment(request):
    context = {}
    user = request.user
    # Retrieve the contract using the uniqueId or return a 404 error if not found
    uniqueId = request.session['contract_uniqueId']
    contract = get_object_or_404(Contract, uniqueId=uniqueId, company_account__user=user)
    request.session['contract_uniqueId'] = contract.uniqueId

    #GEt contract
    headers = {
        "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json"
    }
    url = settings.TRANSACTION_URL
    plan_id = contract.plan_code
    unique_ref = str(uuid4()).split('-')[4]
    data = {
        "email": request.user.email,
        "amount": "0",
        "plan": plan_id,
        "callback_url":request.build_absolute_uri(reverse('initiate-subscription-success')),
        "reference": f"ref_{unique_ref}",  # Generate a unique reference
        "metadata": {
            "custom_fields": [
                {
                    "display_name": "Unique ID",
                    "variable_name": "uniqueId",
                    "value": contract.uniqueId
                }
            ]
        }
    }

    # Send the request to Paystack
    response = requests.post(url, headers=headers, json=data)
    response_data = response.json()

    if response.status_code == 200 and response_data.get('status'):
        request.session['payment_reference'] = response_data['data']['reference']
        redirect_url = response_data['data']['authorization_url']
        return redirect(redirect_url)
    else:
        # Handle error
        error_message = response_data.get('message', 'Something went wrong, please try again later.')
        messages.error(request, error_message)
        return redirect('dashboard')





@csrf_exempt
@require_http_methods(['POST'])
def payfast_notify(request):
    # Parse POST data
    pf_data = {key: request.POST.get(key, '') for key in request.POST.keys()}

    # Validate signature
    def validate_signature(data_dict):
        pairs = []
        for key in sorted(data_dict.keys()):
            if key == 'signature':
                continue
            value = str(data_dict[key]).strip()
            if value != '':
                pairs.append(f"{key}={urllib.parse.quote_plus(value)}")
        payload = "&".join(pairs)
        passphrase = getattr(settings, 'PAYFAST_PASSPHRASE', None)
        if passphrase:
            payload = f"{payload}&passphrase={urllib.parse.quote_plus(passphrase)}"
        expected = hashlib.md5(payload.encode('utf-8')).hexdigest()
        return expected == data_dict.get('signature')

    if not validate_signature(pf_data):
        logger.error('Invalid PayFast signature')
        return HttpResponse(status=400)

    # Basic status handling
    payment_status = pf_data.get('payment_status')
    m_payment_id = pf_data.get('m_payment_id')  # our contract uniqueId
    amount_gross = pf_data.get('amount_gross') or pf_data.get('amount')

    try:
        contract = Contract.objects.get(uniqueId=m_payment_id)
    except Contract.DoesNotExist:
        logger.error(f"PayFast notify: contract not found for m_payment_id={m_payment_id}")
        return HttpResponse(status=200)

    if payment_status == 'COMPLETE':
        # Mark once-off as paid and create order
        contract.paid = True
        contract.date_paid = timezone.localtime(timezone.now())
        contract.save()
        create_order_after_payment(contract)
    elif payment_status == 'CANCELLED':
        logger.info(f"PayFast notify: payment cancelled for contract {m_payment_id}")
    else:
        logger.info(f"PayFast notify: status={payment_status} for contract {m_payment_id}")

    return HttpResponse(status=200)






def initiate_success(request):
    context = {}
    # PayFast will redirect here via PAYFAST_RETURN_URL; just show success page
    return redirect('success')




def initiate_subscription_success(request):
    context = {}
    return redirect('subscription-success')




def payment_success(request):
    context = {}
    # Optional: attach contract context for display
    unique_id = request.session.get('contract_uniqueId')
    if unique_id:
        try:
            contract = Contract.objects.get(uniqueId=unique_id)
            context['contract'] = contract
        except Contract.DoesNotExist:
            pass
    messages.success(request, 'Payment completed successfully.')
    return render(request, 'front/success.html', context)




def subscription_payment_success(request):
    context = {}
    return render(request, 'front/subscription-success.html', context)


def payment_cancel(request):
    messages.error(request, 'Payment was cancelled.')
    return redirect('dashboard')

















































###
##
#
