from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Platform

class CustomUserAdmin(UserAdmin):
    model = CustomUser
    # Champs à afficher dans la liste
    list_display = ("username", "email", "first_name", "last_name", "is_staff", "is_onboarding_completed")
    # Champs pour les filtres
    list_filter = ("is_staff", "is_superuser", "is_active", "groups")
    # Champs visibles dans la page de modification
    fieldsets = (
        (None, {"fields": ("username", "password", "djstripe_customer")}),
        ("Informations personnelles", {"fields": ("first_name", "last_name", "email", "country")}),
        ("Onboarding", {"fields": ("platforms", "domain", "personality", "objectives", "frequency", "user_target")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Dates importantes", {"fields": ("last_login", "date_joined")}),
    )
    # Utilisation de filter_horizontal pour ManyToMany fields pour une meilleure gestion dans l'admin
    filter_horizontal = ("platforms",)
    # Champs utilisés pour créer un nouvel utilisateur via l’admin
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("username", "email", "password1", "password2"),
        }),
    )
    search_fields = ("username", "email", "first_name", "last_name")
    ordering = ("username",)

# Enregistrement des modèles
admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Platform)
