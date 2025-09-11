from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('7f7e-490a-be82-74f33640-281a/', admin.site.urls),
    ##HOME VIEWS
    path('',include('front.urls')),

    ## ACCOUNT VIEW
    path('trailer-ads/',include('account.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
