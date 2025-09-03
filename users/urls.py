from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'users'

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit-edit/', views.edit_profile_view, name='edit_profile'),
    path('profile/edit-onboarding/', views.edit_onboarding_view, name='edit_onboarding'),
    path('profile/edit-field/<str:field_name>/', views.edit_field_view, name='edit_field'),
    path('profile/cancel-field/<str:field_name>/', views.cancel_edit_field_view, name='cancel_edit_field'),

    # URLs pour le premier onboarding étape par étape HTMX
    path('onboarding/step1/', views.onboarding_step1, name='onboarding_step1'),
    path('onboarding/step2/', views.onboarding_step2, name='onboarding_step2'),
    path('onboarding/step3/', views.onboarding_step3, name='onboarding_step3'),
    path('onboarding/step4/', views.onboarding_step4, name='onboarding_step4'),
    path('onboarding/step5/', views.onboarding_step5, name='onboarding_step5'),
    path('onboarding/step6/', views.onboarding_step6, name='onboarding_step6'),
    path('onboarding/step7/', views.onboarding_step7, name='onboarding_step7'),
    path('onboarding/step8/', views.onboarding_step8, name='onboarding_step8'),

    # URL pour la page principale d'onboarding
    path('onboarding/', views.onboarding_home, name='onboarding'),
]
