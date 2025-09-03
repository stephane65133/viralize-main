from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('users/', include('users.urls')),
    path('projects/', include('projects.urls')),
    path('outliers/', include('outliers.urls')),
    path('', lambda request: redirect('projects:list'), name='home'),
    path("stripe/", include("djstripe.urls", namespace="djstripe")),
    path("pricing-page/", views.pricing_page, name="pricing_page"),
    path("checkout/", views.checkout_session, name="checkout"),
    path("success/", views.success, name="success"),
    path("cancel/", views.cancel, name="cancel"),
]
