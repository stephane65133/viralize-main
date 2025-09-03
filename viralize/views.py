from django.shortcuts import render, redirect
from djstripe.models import Product, Price, Customer
from django.contrib.auth.decorators import login_required
import stripe
from django.conf import settings
from django.http import HttpResponse, HttpResponseRedirect
from django.urls import reverse
from djstripe.views import ProcessWebhookView

stripe.api_key = settings.STRIPE_TEST_SECRET_KEY

@login_required
def home(request):
    if not request.user.is_onboarding_completed():
        return redirect('users:onboarding')
    else:
        return redirect('projects:calendar')
    

def pricing_page(request):
    return render(request, 'pricing_page.html', {
        'products': Product.objects.all()
    })

@login_required
def checkout_session(request):
    price_id = request.GET.get('price_id')
    try:
        price = Price.objects.get(id=price_id)
    except Price.DoesNotExist:
        return HttpResponse("Price not found", status=404)

    customer, _ = Customer.get_or_create(subscriber=request.user)

    try:
        checkout_session = stripe.checkout.Session.create(
            customer=customer.id,
            payment_method_types=['card'],
            line_items=[
                {
                    'price': price.id,
                    'quantity': 1,
                },
            ],
            mode='subscription',
            success_url=request.build_absolute_uri(reverse('success')),
            cancel_url=request.build_absolute_uri(reverse('cancel')),
        )
        return HttpResponseRedirect(checkout_session.url)
    except Exception as e:
        return HttpResponse(str(e))

def success(request):
    return render(request, 'projects/success.html')

def cancel(request):
    return render(request, 'projects/cancel.html')

class StripeWebhookView(ProcessWebhookView):
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)