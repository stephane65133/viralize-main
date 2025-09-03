from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm, AuthenticationForm
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from django_countries.widgets import CountrySelectWidget

User = get_user_model()

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user

class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'country']

class OnboardingForm(forms.ModelForm):
    # Utilisation d'un widget CheckboxSelectMultiple pour ManyToManyField platforms
    platforms = forms.ModelMultipleChoiceField(
        queryset=None,
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Plateformes"
    )

    class Meta:
        model = User
        fields = ["platforms", "domain", "personality", "frequency"]
        widgets = {
            'country': CountrySelectWidget(
                attrs={
                    'class': 'mt-1 block w-full border-gray-300 rounded shadow-sm focus:ring focus:border-blue-300'
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Initialiser le queryset de platforms dynamiquement
        from .models import Platform
        self.fields['platforms'].queryset = Platform.objects.all()

class CustomAuthenticationForm(AuthenticationForm):
    error_messages = {
        'invalid_login': _(
            "Nom d'utilisateur ou mot de passe incorrect."
        ),
        'inactive': _("Ce compte est inactif."),
    }
