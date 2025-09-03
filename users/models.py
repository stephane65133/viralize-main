from django.contrib.auth.models import AbstractUser
from django.db import models
from django_countries.fields import CountryField
from djstripe.models import Customer

class Platform(models.Model):
    """
    Modèle représentant une plateforme vidéo possible.
    Utilisé pour relation many-to-many avec CustomUser.
    """
    code = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name

class CustomUser(AbstractUser):
    # General infos
    first_name = models.CharField(max_length=30, blank=True)
    last_name = models.CharField(max_length=30, blank=True)
    email = models.CharField(max_length=30, blank=True)
    country = CountryField(blank_label="(choisir un pays)", default="FR")
    djstripe_customer = models.ForeignKey(
        Customer, null=True, blank=True, on_delete=models.SET_NULL, related_name="user"
    )

    # Onboarding infos
    platforms = models.ManyToManyField(Platform, blank=True, related_name="users")
    domain = models.TextField(blank=True)
    personality = models.TextField(blank=True)
    objectives = models.TextField(blank=True)
    frequency = models.IntegerField(default=0)
    user_target = models.TextField(
        help_text="Cible de l'utilisateur (ex : jeunes adultes, entrepreneurs, passionnés de tech)", 
        blank=True
    )

    def is_onboarding_completed(self):
        """
        Vérifie si toutes les étapes de l'onboarding ont été complétées.
        Returns:
            bool: True si tous les champs d'onboarding sont remplis, False sinon.
        """
        # Vérifie que l'utilisateur a au moins une plateforme sélectionnée
        # if not self.platforms.exists():
        #     return False
            
        # Liste des champs à vérifier
        fields_to_check = [
            self.domain,
            self.personality,
            self.objectives,
            self.frequency
        ]
        
        # Vérifie que tous les champs sont remplis
        return all(bool(field) for field in fields_to_check)
