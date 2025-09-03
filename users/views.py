from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.contrib import messages
from django.http import HttpResponse
from django import forms
from .forms import CustomUserCreationForm, ProfileForm, OnboardingForm, CustomAuthenticationForm
from django_countries import countries

class CustomLoginView(LoginView):
    template_name = 'users/login.html'
    authentication_form = CustomAuthenticationForm

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['nav_hidden'] = True  # ou 'is_auth_page' = True selon ton choix
        return context


@login_required
def onboarding_home(request):
    """Vue qui sert la page principale d'onboarding avec le conteneur HTMX."""
    return render(request, "users/onboarding/onboarding.html")


# ---------- Premiers onboarding étape par étape via HTMX ----------

# Pour le premier onboarding "step-by-step" avec les étapes créées en fragments HTMX,
# on va créer une vue par étape, où chacune sauvegarde les données partiellement
# dans le modèle CustomUser lié à l'utilisateur connecté.
# Les réponses seront des fragments HTMX nouveaux à afficher à chaque étape.
# Le dernier étape peut rediriger vers profil ou une page de confirmation.

@login_required
def onboarding_step1(request):
    """
    Étape 1 onboarding - Présentation Lisa
    Simple retour du fragment, étape suivante.
    """
    if request.method == "POST":
        # Simple passage à l'étape 2 en swappant le fragment
        return render(request, "users/onboarding/fragments/step2.html")
    else:
        return render(request, "users/onboarding/fragments/step1.html")

@login_required
def onboarding_step2(request):
    """
    Étape 2 onboarding - Prénom et Nom
    Sauvegarde first_name, last_name
    """
    if request.method == "POST":
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        context = {
            "first_name": first_name,
            "last_name": last_name,
        }
        if not first_name or not last_name:
            # En cas d'erreur on reste sur la même étape avec message d'erreur minimal (à compléter)
            context["error"] = "Merci de remplir prénom et nom."
            return render(request, "users/onboarding/fragments/step2.html", context)
        # Sauvegarde
        user = request.user
        user.first_name = first_name
        user.last_name = last_name
        user.save(update_fields=["first_name", "last_name"])
        # Passage étape 3
        print(" saved step 2 success")
        return render(request, "users/onboarding/fragments/step3.html")
    else:
        # GET méthode, on affiche le fragment initial
        return render(request, "users/onboarding/fragments/step2.html")

@login_required
def onboarding_step3(request):
    """
    Étape 3 onboarding - Plateforme(s)
    Sauvegarde 'platform' dans user (comme champ CharField),
    mais ici on sélectionne plusieurs plateformes, donc il faudra gérer ça.
    On stockera les valeurs séparées par des virgules.
    """
    if request.method == "POST":
        platforms = request.POST.getlist("platforms")  # liste des plateformes choisies
        # Limitation max 3 plateformes comme demandé
        platforms = platforms[:3]

        if not platforms:
            context = {"error": "Veuillez sélectionner au moins une plateforme."}
            return render(request, "users/onboarding/fragments/step3.html", context)

        # Sauvegarde des plateformes sélectionnées (ManyToMany)
        user = request.user
        from .models import Platform
        selected_platform_objs = Platform.objects.filter(code__in=platforms)
        user.platforms.set(selected_platform_objs)
        user.save()

        print(" saved step 3 success")
        return render(request, "users/onboarding/fragments/step4.html")
    else:
        return render(request, "users/onboarding/fragments/step3.html")

@login_required
def onboarding_step4(request):
    """
    Étape 4 onboarding - Niche
    Sauvegarde dans 'domain' (champ CharField)
    """
    if request.method == "POST":
        niche = request.POST.get("niche", "").strip()
        if not niche:
            context = {"error": "Merci de renseigner votre domaine."}
            return render(request, "users/onboarding/fragments/step4.html", context)

        user = request.user
        user.domain = niche
        user.save(update_fields=["domain"])
        print(" saved step 4 success")
        return render(request, "users/onboarding/fragments/step5.html")
    else:
        return render(request, "users/onboarding/fragments/step4.html")

@login_required
def onboarding_step5(request):
    """
    Étape 5 onboarding - Personnalité
    Sauvegarde dans 'tone' (champ CharField) - adapté au contenu !
    """
    if request.method == "POST":
        personality = request.POST.get("personality", "").strip()
        if not personality:
            context = {"error": "Merci de décrire votre personnalité."}
            return render(request, "users/onboarding/fragments/step5.html", context)

        user = request.user
        user.personality = personality
        user.save(update_fields=["personality"])
        print(" saved step 5 success")
        return render(request, "users/onboarding/fragments/step6.html")
    else:
        return render(request, "users/onboarding/fragments/step5.html")

@login_required
def onboarding_step6(request):
    """
    Étape 6 onboarding - Objectifs
    Sauvegarde dans 'objectives' (TextField)
    """
    if request.method == "POST":
        main_goal = request.POST.get("main_goal", "").strip()
        if not main_goal:
            context = {"error": "Merci de préciser votre objectif principal."}
            return render(request, "users/onboarding/fragments/step6.html", context)

        user = request.user
        user.objectives = main_goal
        user.save(update_fields=["objectives"])
        print(" saved step 6 success")
        return render(request, "users/onboarding/fragments/step7.html")
    else:
        return render(request, "users/onboarding/fragments/step6.html")

@login_required
def onboarding_step7(request):
    """
    Étape 7 onboarding - Cible utilisateur
    Sauvegarde dans 'user_target' (TextField)
    """
    if request.method == "POST":
        user_target = request.POST.get("user_target", "").strip()
        if not user_target:
            context = {"error": "Merci de préciser votre cible utilisateur."}
            return render(request, "users/onboarding/fragments/step7.html", context)

        user = request.user
        user.user_target = user_target
        user.save(update_fields=["user_target"])
        print(" saved step 7 success", user)
        return render(request, "users/onboarding/fragments/step8.html")
    else:
        return render(request, "users/onboarding/fragments/step7.html")
    
@login_required
def onboarding_step8(request):
    """
    Étape 8 onboarding - Fréquence de publication
    Sauvegarde dans 'frequency' (IntegerField)
    La valeur POST est une chaîne, on convertit en int selon mapping.
    """
    # Mapping des valeurs string reçues => int
    freq_map = {
        "1_per_month": 1,
        "2_per_month": 2,
        "1_per_week": 4,
        "3_per_week": 12,
        "4_per_week": 16,
        "5_per_week": 20,
        "6_per_week": 24,
        "1_per_day": 30,
        "2_per_day": 60,
        "3_per_day": 90,
        "4_per_day": 120,
    }

    if request.method == "POST":
        freq_key = request.POST.get("publish_frequency", "")
        if freq_key not in freq_map:
            context = {"error": "Merci de choisir une fréquence valide."}
            return render(request, "users/onboarding/fragments/step8.html", context)

        user = request.user
        user.frequency = freq_map[freq_key]
        user.save(update_fields=["frequency"])

        # Fin de l'onboarding premier, on redirige (ex : vers profil)
        # Ici on peut envoyer un fragment final ou une simple redirection HTMX
        # Pour la simplicité, on renvoie un fragment final simple.
        print(" saved step 8 success", user)
        return render(request, "users/onboarding/fragments/final_step.html")
    else:
        return render(request, "users/onboarding/fragments/step8.html")


def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Compte créé avec succès!')
            return redirect('users:onboarding')
    else:
        form = CustomUserCreationForm()
    return render(request, 'users/register.html', {'form': form, 'nav_hidden': True})

@login_required
def profile_view(request):
    return render(request, 'users/profile.html', {'user': request.user})

@login_required
def profile_personal_info_view(request):
    """Vue pour le fragment des informations personnelles"""
    return render(request, 'users/profile_personal_info.html', {'user': request.user})

@login_required
def profile_onboarding_view(request):
    """Vue pour le fragment de l'onboarding"""
    return render(request, 'users/profile_onboarding.html', {'user': request.user})

@login_required
def edit_profile_view(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profil mis à jour avec succès!')
            if request.headers.get('HX-Request'):
                return HttpResponse('<div class="alert alert-success">Profil mis à jour!</div>')
            return redirect('users:profile')
    else:
        form = ProfileForm(instance=request.user)

    if request.headers.get('HX-Request'):
        return render(request, 'users/edit_profile_form.html', {'form': form})
    return render(request, 'users/profile.html', {'form': form})

@login_required
def edit_onboarding_view(request):
    if request.method == 'POST':
        form = OnboardingForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profil mis à jour avec succès!')
            if request.headers.get('HX-Request'):
                return HttpResponse('<div class="alert alert-success">Profil mis à jour!</div>')
            return redirect('users:profile')
    else:
        form = OnboardingForm(instance=request.user)

    if request.headers.get('HX-Request'):
        return render(request, 'users/edit_onboarding_form.html', {'form': form})
    return render(request, 'users/profile.html', {'form': form})
@login_required
def edit_field_view(request, field_name):
    allowed_fields = [
        'first_name', 'last_name', 'email', 'country',
        'socials_username', 'domain', 'target', 'style',
        'tone', 'objectives', 'frequency', 'platform'
    ]
    if field_name not in allowed_fields:
        return HttpResponse("Champ non autorisé", status=400)

    profile = request.user

    if request.method == 'POST':
        new_value = request.POST.get('value', '').strip()

        # … your existing validation for email/frequency …

        # Save
        setattr(profile, field_name, new_value)
        profile.save(update_fields=[field_name])

        # Build display value
        if field_name == 'platform':
            display_value = profile.get_platform_display()
        elif field_name == 'country':
            display_value = profile.get_country_display() or "Non renseigné"
        else:
            display_value = new_value or "Non renseigné"

        return render(request, 'users/field_display.html', {
            'field_name': field_name,
            'display_value': display_value,
            'user': profile
        })

    # ---------- GET: render editor ----------
    current_value = getattr(profile, field_name) or ''
    widget_type = 'text'
    field_choices = []

    if field_name == 'platform':
        widget_type = 'select'
        field_choices = [
            ('', '---'),
            ('reels', 'Instagram Reels'),
            ('shorts', 'Youtube Shorts'),
            ('tiktok', 'Tiktok'),
        ]
    elif field_name == 'country':
        widget_type = 'select'
        # List of all country codes + names
        field_choices = list(countries)
    elif field_name == 'objectives':
        widget_type = 'textarea'
    elif field_name == 'email':
        widget_type = 'email'
    elif field_name == 'frequency':
        widget_type = 'number'

    return render(request, 'users/field_edit.html', {
        'field_name': field_name,
        'current_value': current_value,
        'widget_type': widget_type,
        'field_choices': field_choices,
        'user': profile
    })


@login_required
def cancel_edit_field_view(request, field_name):
    """Vue pour annuler l'édition d'un champ"""
    current_value = getattr(request.user, field_name, '')

    # Gérer l'affichage spécial pour certains champs
    display_value = current_value
    if field_name == 'platform':
        display_value = request.user.get_platform_display()

    if not display_value:
        display_value = "Non renseigné"

    return render(request, 'users/field_display.html', {
        'field_name': field_name,
        'display_value': display_value,
        'user': request.user
    })
