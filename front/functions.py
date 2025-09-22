from account.models import *
from django.template.loader import render_to_string
from django.conf import settings
from django.core.mail import EmailMultiAlternatives, EmailMessage, send_mail
from django.utils import timezone
from django.core.files import File
import logging
logger = logging.getLogger(__name__)

import asyncio
loop = asyncio.new_event_loop()

from django.utils.timezone import now
from datetime import timedelta
from datetime import datetime
import requests



def send_welcome_email(user, contract):
    # Prepare the email context
    context = {
        'heading': 'Welcome to Trailer Ads',
        'FirstName': user.first_name,
        'message': (
            f"Thank you for your interest in advertising with us. You have chosen the best package: '<strong>{contract.contract_type}</strong>'. <br><br>Please complete the rest of the required steps so that we get straight to business."
            f"<br><br>Remember that you might have signed your contract today, but your order will be created and become active once the payment with an Amount of: <strong>R{contract.contract_amount}</strong> has reflected in our account. We have also attached your signed contract for your perusal."
            "<br><br>Thank you again for choosing Trailer Ads."
        )
    }

    # Render the email content
    subject = 'Welcome to Trailer Ads'
    from_email = settings.DEFAULT_FROM_EMAIL
    to = [user.email]
    # Debug: Print the email context
    print("Email context:", context)

    html_content = render_to_string('email/basic.html', context)
    # Debug: Print the rendered HTML content
    print("Rendered HTML content:", html_content)

    email = EmailMessage(subject, html_content, from_email, to)
    email.content_subtype = "html"  # Set the email content to HTML

    # Attach the signed contract if available which should be available because if the user didn't sign then we are not sending any email
    if contract.signed_contract_pdf:
        email.attach(contract.signed_contract_pdf.name, contract.signed_contract_pdf.read(), 'application/pdf')

    try:
        email.send(fail_silently=False)
        print("Email sent successfully")
    except:
        print("Failed to send email")



def send_payment_notification_to_admin(payment):
    subject = f"New Payment Received: {payment.pf_payment_id}"
    message = f"""
    A new payment has been received.
    Payment ID: {payment.pf_payment_id}
    Amount Gross: {payment.amount_gross}
    Amount Fee: {payment.amount_fee}
    Amount Net: {payment.amount_net}
    M Payment ID: {payment.m_payment_id}
    Email Address: {payment.email_address}
    Item Name: {payment.item_name}
    Merchant ID: {payment.merchant_id}



    Regards,
    Web Master
    """

    send_mail(
        subject,
        message,
        settings.EMAIL_HOST_USER,
        [settings.ADMIN_EMAIL],
        fail_silently=False,
    )




def send_awaiting_designs_email(client):
    # Prepare the email context
    context = {
        'heading': 'Awaiting Your Designs',
        'FirstName': client.first_name,
        'message': (
            "We are currently awaiting your design submissions. <br><br>"
            "Please login to your dashboard and upload your designs at your earliest convenience so we can proceed with your order. <br><br>"
            "Thank you for your co-operation."
        )
    }

    # Render the email content
    subject = 'Awaiting Your Designs'
    from_email = settings.DEFAULT_FROM_EMAIL
    to = [client.email]

    html_content = render_to_string('email/basic.html', context)

    email = EmailMessage(subject, html_content, from_email, to)
    email.content_subtype = "html"  # Set the email content to HTML

    try:
        email.send(fail_silently=False)
    except:
        pass



def send_designs_awaiting_approval_email(client):
    # Prepare the email context
    context = {
        'heading': 'Designs Awaiting Approval',
        'FirstName': client.first_name,
        'message': (
            "Thank you for providing the designs. We have received them and will review them shortly. <br><br>"
            "Please login to your dashboard for tracking your order status effectively. <br><br>"
            "Thank you for your cooperation."
        )
    }

    # Render the email content
    subject = 'Designs Awaiting Approval'
    from_email = settings.DEFAULT_FROM_EMAIL
    to = [client.email]

    html_content = render_to_string('email/basic.html', context)

    email = EmailMessage(subject, html_content, from_email, to)
    email.content_subtype = "html"  # Set the email content to HTML

    try:
        email.send(fail_silently=False)
    except:
        pass





def create_order_after_payment(contract):
    #create the order
    order = Order.objects.create(
    contract=contract,
    status='CREATED')

    # Copy designs from contract to order
    if contract.design_side1:
        with contract.design_side1.open('rb') as file:
            order.design_side1.save(contract.design_side1.name, File(file))

    if contract.design_side2:
        with contract.design_side2.open('rb') as file:
            order.design_side2.save(contract.design_side2.name, File(file))

    if contract.design_side3:
        with contract.design_side3.open('rb') as file:
            order.design_side3.save(contract.design_side3.name, File(file))


    #create the first event
    event = Event.objects.create(
    order=order,
    event_title='Order Placed',
    event_description='An order has been created susscessfully',
    event_type = 'CREATED')


    if order.design_side1:
        order.status = "DESIGNS WAITING FOR APPROVAL"
        order.location = contract.location
        order.save()

        event2 = Event.objects.create(
        order=order,
        event_title='Designs Uploaded',
        event_description='Your designs have been uploaded, once they get approved by the company the status will change',
        event_type = 'DESIGNS WAITING FOR APPROVAL',)
        #send an email
        loop.run_in_executor(None, send_designs_awaiting_approval_email, client)
    else:
        order.status = "AWAITING DESIGNS"
        order.save()

        event3 = Event.objects.create(
        order=order,
        event_title='AWAITING DESIGNS',
        event_description='You need to upload your trailer designs so that the trailer admins can proceed with the next step',
        event_type = 'AWAITING DESIGNS')

        # TODO: Send email to user --- we are awaiting your designs
        client = order.contract.company_account.user
        loop.run_in_executor(None, send_awaiting_designs_email, client)

    return order



#for subscriptions
def create_payment_record(event):
    data = event.get('data', {})
    #For extracting custom fields from meta data
    metadata = data['metadata']
    custom_fields = metadata.get('custom_fields', [])
    custom_field_values = {field['variable_name']: field['value'] for field in custom_fields}
    depositId = custom_field_values.get('depositId')
    uniqueId = custom_field_values.get('uniqueId')

    logger.info(f"Processing payment for uniqueId: {uniqueId}, depositId: {depositId}")

    # Create or get the customer record
    if not PaystackPayment.objects.filter(reference=data['reference']).exists():

        try:
            # Create the payment record
            payment = PaystackPayment.objects.create(
                status =data['status'],
                reference =data['reference'],
                amount=data['amount'],
                paid_at=data['paid_at'],
                ip_address=data['ip_address'],
                authorization_code=data['authorization']['authorization_code'],
                bin=data['authorization']['bin'],
                last4=data['authorization']['last4'],
                exp_month=data['authorization']['exp_month'],
                exp_year=data['authorization']['exp_year'],
                card_type=data['authorization']['card_type'],
                bank=data['authorization']['bank'],
                reusable = data['authorization']['reusable'],
                signature=data['authorization']['signature'],
                email=data['customer']['email'])  #link the payment to the order

            # Try to get the contract first
            if uniqueId:
                contract = Contract.objects.get(uniqueId=uniqueId)
                logger.info(f"Found contract with uniqueId: {uniqueId}")
                payment.contract_Id = uniqueId
                payment.save()
            elif depositId:
                contract = Contract.objects.get(depositId=depositId)
                logger.info(f"Found contract with depositId: {depositId}")
                payment.depositId = depositId
                payment.save()
            else:
                raise ValueError("Neither uniqueId nor depositId provided")

            send_mail(
                'Paystack Webhook Processed',
                f'Successfully processed payment with reference {payment.reference}. and updated contract info',
                'trailer.ads@tati.digital',
                ['admin@careers-portal.co.za'],
                fail_silently=False,)
        except Exception as e:
            logger.error(f"Error creating payment: {e}")
            send_mail(
                'Error in Creating Payment',
                f'Error occurred: {e}',
                'trailer.ads@tati.digital',
                ['admin@careers-portal.co.za'],
                fail_silently=False,)



def create_subscription(data):

    try:
        start_date=timezone.localtime(timezone.now())
        #end_date calculations
        if data['plan']['plan_code'] == settings.PLANA:
            end_date=start_date + timedelta(days=30*3)
        elif data['plan']['plan_code'] == settings.PLANB:
            end_date=start_date + timedelta(days=30*6)
        elif data['plan']['plan_code'] == settings.PLANC:
            end_date=start_date + timedelta(days=30*12)
        else:
            raise ValueError("Invalid plan code")

        # Create the subscription record
        if not Subscription.objects.filter(subscription_code=data['subscription_code']).exists():
            subscription = Subscription.objects.create(
                status=data['status'],
                subscription_code=data['subscription_code'],
                email_token=data['email_token'],
                amount=data['amount'],
                next_payment_date=data['next_payment_date'],
                plan_code=data['plan']['plan_code'],
                authorization_code=data['authorization']['authorization_code'],
                signature=data['authorization']['signature'],
                email=data['customer']['email'],
                start_date=start_date,
                end_date=end_date)

    except Exception as e:
        logger.error(f"Error creating subscription: {e}", exc_info=True)
        send_mail(
            'Error in Creating Subscription',
            f'Error occurred: {e}',
            'trailer.ads@tati.digital',
            ['admin@careers-portal.co.za'],
            fail_silently=False)




def initiate_subscription_payment_internal(contract, user_email, authorization_code):
    headers = {
        "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json"
    }
    url = settings.SUBSCRIPTION_URL
    plan_id = contract.plan_code
    data = {
        "customer": {
            "email": user_email
        },
        "plan": plan_id,
        "authorization": authorization_code,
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
    send_mail(
        'response data',
        f'{response_data}',
        'trailer.ads@tati.digital',
        ['admin@careers-portal.co.za'],
        fail_silently=False)

    if response.status_code == 200 and response_data.get('status'):
        logger.info("Subscription created successfully.")
        send_mail(
            'Subscription created successfully.',
            f'{response.status_code}',
            'trailer.ads@tati.digital',
            ['admin@careers-portal.co.za'],
            fail_silently=False)
    else:
        logger.error(f"Error creating subscription: {response_data.get('message')}")




def update_plan_fields_on_contract(data, contract):

    start_date=timezone.localtime(timezone.now())
    if data['plan']['plan_code'] == settings.PLANA:
        end_date=start_date + timedelta(days=30*3)
    elif data['plan']['plan_code'] == settings.PLANB:
        end_date=start_date + timedelta(days=30*6)
    elif data['plan']['plan_code'] == settings.PLANC:
        end_date=start_date + timedelta(days=30*12)
    else:
        raise ValueError("Invalid plan code")

    # Update the contract with the start and end dates for subscription
    if not contract.contract_type == 'Once Off Trailer Purchase':
        contract.active = True
        contract.start_date = start_date
        contract.end_date = end_date
        contract.plan_code = data['plan']['plan_code']
        contract.paid = True
        contract.date_paid = data['paid_at']
        contract.save()
        send_mail(
            'Contract updated with plan payment info',
            'Contract updated with plan info, all is well here',
            'trailer.ads@tati.digital',
            ['admin@careers-portal.co.za'],
            fail_silently=False)



def update_deposit_fields_on_contract(contract):
    contract.deposit_paid=True
    contract.deposit_date_paid=timezone.localtime(timezone.now())
    contract.save()
    send_mail(
        'Contract updated with deposit info',
        'Contract updated with deposit info, all is well here',
        'trailer.ads@tati.digital',
        ['admin@careers-portal.co.za'],
        fail_silently=False)



def check_both_deposit_and_subscription(contract):
    if contract.paid == True and contract.deposit_paid == True:
        create_order_after_payment(contract)
    else:
        send_mail(
            'One of the fees',
            'One of the fees is not yet paid',
            'trailer.ads@tati.digital',
            ['admin@careers-portal.co.za'],
            fail_silently=False)
