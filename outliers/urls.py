from django.urls import path
from . import views

app_name = 'outliers'

urlpatterns = [
    path('ig-outliers/', views.ig_outliers_view, name='ig_outliers'),
    path('ig-outliers/api', views.InstagramOutliersAPI.as_view(), name='ig_outliers_api'),
]
