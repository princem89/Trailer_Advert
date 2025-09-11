from pathlib import Path
import os
from django.contrib.messages import constants as messages



# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

MESSAGE_TAGS = {
    messages.DEBUG: 'info',
    messages.INFO: 'info',
    messages.SUCCESS: 'success',
    messages.WARNING: 'warning',
    messages.ERROR: 'danger',
}


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/4.2/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'jdlhjs#$R%^&uyhgffvdfjgdlhvfER$%^&*6utyhmgvlohbdfsveiyqhojdkacfWE#$%^&Uytgdfmsdjflneqadvfledn'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = ['localhost', '41.76.110.177', '0.0.0.0', 'trailer-advertising.co.za', 'www.trailer-advertising.co.za']
# WEBSITE_DOMAIN = 'https://business-plan.ai'
WEBSITE_DOMAIN = 'https://trailer-advertising.co.za/'


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    ##My apps
    'account',
    'front',
    ## Third Party Apps
    'crispy_forms',
    'paystack',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'trailer.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS':[os.path.join(BASE_DIR,'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'trailer.wsgi.application'


# Database
# https://docs.djangoproject.com/en/4.2/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql_psycopg2',
        'NAME': 'trailer',
        'USER': 'traileruser',
        'PASSWORD': 'k*3gKx471^*_p599hndypby3$@72',
        'HOST': 'localhost',
        'PORT': '',
    }
}


# Password validation
# https://docs.djangoproject.com/en/4.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/4.2/topics/i18n/

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'Africa/Johannesburg'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/4.2/howto/static-files/

STATIC_URL = 'static/'

# Default primary key field type
# https://docs.djangoproject.com/en/4.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'




STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR,'staticfiles')
MEDIA_URL = '/uploads/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'uploads')
STATICFILES_DIRS = [os.path.join(BASE_DIR,'static')]


##Email Stuff
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'cp51.domains.co.za'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'advert@trailer-advertising.co.za'
EMAIL_HOST_PASSWORD = '*##*Px731'
DEFAULT_FROM_EMAIL = 'advert@trailer-advertising.co.za'
ADMIN_EMAIL = 'advert@trailer-advertising.co.za'


#PAYFAST Details
SANDBOX_MODE = True  # Set to True for testing
PAYFAST_MERCHANT_ID = '10033717'
PAYFAST_MERCHANT_KEY = 'trszawema9uvy'
PAYFAST_PASSPHRASE = 'p58W-O3sC-Whiu-fi3t-rl90-njvj'
PAYFAST_RETURN_URL = 'http://41.76.110.177:8116/success/'
PAYFAST_CANCEL_URL = 'http://41.76.110.177:8116/cancel/'
PAYFAST_NOTIFY_URL = 'http://41.76.110.177:8116/notify/'
PAYFAST_URL = 'https://sandbox.payfast.co.za/eng/process'


#Paystack Payment Details
PAYSTACK_SECRET_KEY = 'sk_test_eea0ad257d9985120f0175c8d48fd4b50416dd47'
PAYSTACK_PUBLIC_KEY = 'pk_test_9bde1c2c5dbc62a142488fac99450b37eb655350'


#PAYSTACK PLANS
PLANA = 'PLN_3zjc6s82lwq0gqm'  #3 months plan
PLANB = 'PLN_ylugfcpscx37tnc'  #6 months plan
PLANC = 'PLN_2elreey3ww7hp1n'  #12 months plan
TRANSACTION_URL = "https://api.paystack.co/transaction/initialize"
SUBSCRIPTION_URL = "https://api.paystack.co/subscription"
CHARGE_URL = 'https://api.paystack.co/transaction/charge_authorization'
CALLBACK_URL = 'https://trailer-advertising/success/'


ONCE_OFF_AMT = '49000.00'
THREE_MONTH_AMT = '8499.00'
SIX_MONTH_AMT = '7499.00'
TWELVE_MONTH_AMT = '6499.00'
















##
