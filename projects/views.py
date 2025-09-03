from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.urls import reverse
from django.utils import timezone
from django.http import HttpResponse, HttpResponseBadRequest
from .models import Idea, Script
from users.models import CustomUser
from .forms import ScriptStepForm
import requests
from datetime import timedelta, date as dt_date

# Nombre d'idées par page
PAGE_SIZE = 10

PROD_IDEA_WEBHOOK = "https://n8n.srv859997.hstgr.cloud/webhook-test/viralize-hook-2025"
PROD_SCRIPT_WEBHOOK = "https://n8n.srv859997.hstgr.cloud/webhook-test/webhook-2-Viralize"
DEV_IDEA_WEBHOOK = "https://n8n.srv859997.hstgr.cloud/webhook-test/viralize-hook-2025"
DEV_SCRIPT_WEBHOOK = "https://n8n.srv859997.hstgr.cloud/webhook-test/webhook-2-Viralize"

def fetch_idea_from_api(user):
    payload = {
        "domain": getattr(user, "domain", ""),
        "objectives": getattr(user, "objectives", ""),
        "personality": getattr(user, "personality", ""),
    }
    headers = {'Content-Type': 'application/json'}
    response = requests.get(PROD_IDEA_WEBHOOK, headers=headers, json=payload)
    if response.status_code == 200:
        return response.json().get("output")
    return None

def fetch_script_from_api(user, duration, format, idea, tone, script_target):
    payload = {
        "domain": getattr(user, "domain", ""),
        "personality": getattr(user, "personality", ""),
        "duration": duration,
        "format": format,
        "idea": idea.text,
        "script_target": script_target,
        "tone": tone,
    }
    headers = {'Content-Type': 'application/json'}
    response = requests.get(PROD_SCRIPT_WEBHOOK, headers=headers, json=payload)
    if response.status_code == 200:
        return response.json().get("output")
    return None

def fetch_ideas_from_api(user):
    payload = {
        "domain": getattr(user, "domain", ""),
        "objectives": getattr(user, "objectives", ""),
        "personality": getattr(user, "personality", ""),
    }
    headers = {'Content-Type': 'application/json'}
    response = requests.get(PROD_IDEA_WEBHOOK, headers=headers, json=payload)
    if response.status_code == 200:
        data = response.json()
        # Extract the ideas in order: idea1, idea2, idea3
        return [data.get(f'idea{i}') for i in range(1, 4) if data.get(f'idea{i}')]
    return []

def create_new_idea(user):
    idea_text = fetch_idea_from_api(user)
    if idea_text:
        return Idea.objects.create(user=user, text=idea_text)
    else:
        return Idea.objects.create(user=user, text="Idée par défaut car erreur API")

def create_new_ideas(user):
    idea_texts = fetch_ideas_from_api(user)
    created_ideas = []

    for text in idea_texts[:3]:  # Limiter à 3 idées
        created_ideas.append(Idea.objects.create(user=user, text=text))

    return created_ideas

@login_required
def idea_list(request):
    """
    Affiche la liste paginée des idées de l'utilisateur connecté.
    Si c'est une requête HTMX (pagination), on ne renvoie que le fragment.
    """
    user = request.user
    onboarding = bool(
        user.frequency > 0
    )

    # 1. Récupérer les idées de l'user, ordre décroissant, optimisation SQL
    qs = (
        Idea.objects
        .filter(user=request.user)
        .select_related('user')
        .order_by('-created_at')
    )

    # 2. Pagination
    paginator = Paginator(qs, PAGE_SIZE)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'onboarding': onboarding,
        'ideas': page_obj.object_list,
        'page_obj': page_obj,
    }

    # 3. Si requête HTMX, on renvoie uniquement la partie list + nav
    if request.headers.get('HX-Request'):
        return render(request, 'projects/_idea_list_fragment.html', context)

    # 4. Sinon, on renvoie la page complète
    return render(request, 'projects/idea_list.html', context)


@login_required
def idea_detail(request, pk):
    """
    Affiche la fiche détaillée d'une idée avec tous ses scripts.
    """
    idea = get_object_or_404(
        Idea.objects
        .select_related('user')
        .prefetch_related('scripts'),
        pk=pk,
        user=request.user
    )

    scripts = idea.scripts.order_by('-date', '-created_at').all()

    # Vérifier s'il reste des idées en session
    has_next_idea = bool(request.session.get('remaining_ideas', []))

    context = {
        'idea': idea,
        'scripts': scripts,
        'has_next_idea': has_next_idea,
    }

    if request.headers.get('HX-Request'):
        # Requête HTMX: renvoyer uniquement le fragment
        return render(request, 'projects/_idea_detail.html', context)

    # Requête classique: renvoyer la page complète
    return render(request, 'projects/idea_detail.html', context)


@login_required
def idea_create(request):
    """Vue pour créer une nouvelle idée"""
    if request.method == 'POST':
        # Création de trois nouvelles idées
        new_ideas = create_new_ideas(request.user)

        # Stocker les deux idées restantes dans la session
        if len(new_ideas) > 1:
            request.session['remaining_ideas'] = [idea.pk for idea in new_ideas[1:]]

        # Rediriger vers la première idée créée
        print(len(new_ideas))
        first_idea = new_ideas[0]
        # irst_idea = new_ideas.first()

        if request.headers.get('HX-Request'):
            response = HttpResponse(status=204)  # No Content
            response['HX-Redirect'] = reverse('projects:idea_detail', args=[first_idea.pk])
            return response

        return redirect('projects:idea_detail', pk=first_idea.pk)

    return render(request, 'projects/idea_form.html', {})

    # Création de l'idée via la fonction utilitaire
    create_idea_for_project(project, request.user)

    # Recharger l'idée la plus récente (ou la dernière créée)
    ideas = list(project.ideas.all().order_by('created_at'))
    idea_index = len(ideas) - 1
    current_idea = ideas[idea_index] if idea_index >= 0 else None

    context = {
        'project': project,
        'idea': current_idea,
        'idea_index': idea_index,
        'total_ideas_minus_one': idea_index,
    }

    return render(request, 'projects/_project_detail.html', context)

@login_required
def script_home(request, idea_pk):
    """Vue qui sert la page principale de création de script avec le conteneur HTMX."""
    idea = get_object_or_404(Idea, pk=idea_pk, user=request.user)
    
    # Nettoyer les données de session précédentes pour cette idée
    session_key = f'script_data_{idea_pk}'
    if session_key in request.session:
        del request.session[session_key]
    
    return render(request, "projects/script/script_create.html", {
        'idea': idea,
        'tone_choices': Script.TONE_CHOICES
    })


# ---------- Création de script étape par étape via HTMX ----------

@login_required
def script_step1(request, idea_pk):
    """
    Étape 1 - Choix du ton
    Sauvegarde le ton et passe à l'étape 2
    """
    idea = get_object_or_404(Idea, pk=idea_pk, user=request.user)
    session_key = f'script_data_{idea_pk}'
    
    if request.method == "POST":
        tone = request.POST.get("tone", "").strip()
        context = {
            "idea": idea,
            "tone": tone,
        }
        
        if not tone:
            context["error"] = "Merci de sélectionner un ton."
            context["tone_choices"] = Script.TONE_CHOICES
            return render(request, "projects/script/fragments/step1.html", context)
        
        # Sauvegarde en session
        script_data = request.session.get(session_key, {})
        script_data['tone'] = tone
        request.session[session_key] = script_data
        
        # Passage étape 2
        return render(request, "projects/script/fragments/step2.html", {"idea": idea})
    else:
        # GET : afficher le fragment initial
        context = {
            "idea": idea,
            "tone_choices": Script.TONE_CHOICES
        }
        return render(request, "projects/script/fragments/step1.html", context)


@login_required
def script_step2(request, idea_pk):
    """
    Étape 2 - Choix de la date
    Sauvegarde la date et passe à l'étape 3
    """
    idea = get_object_or_404(Idea, pk=idea_pk, user=request.user)
    session_key = f'script_data_{idea_pk}'
    
    if request.method == "POST":
        date_str = request.POST.get("date", "").strip()
        context = {
            "idea": idea,
            "date": date_str,
        }
        
        if not date_str:
            context["error"] = "Merci de sélectionner une date."
            return render(request, "projects/script/fragments/step2.html", context)
        
        # Valider le format de date
        try:
            from datetime import datetime
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            context["error"] = "Format de date invalide."
            return render(request, "projects/script/fragments/step2.html", context)
        
        # Sauvegarde en session
        script_data = request.session.get(session_key, {})
        script_data['date'] = date_str
        request.session[session_key] = script_data
        
        # Passage étape 3
        return render(request, "projects/script/fragments/step3.html", {"idea": idea})
    else:
        # GET : afficher le fragment initial
        return render(request, "projects/script/fragments/step2.html", {"idea": idea})


@login_required
def script_step3(request, idea_pk):
    """
    Étape 3 - Choix de la durée
    Sauvegarde la durée et passe à l'étape 4
    """
    idea = get_object_or_404(Idea, pk=idea_pk, user=request.user)
    session_key = f'script_data_{idea_pk}'
    
    if request.method == "POST":
        duration_minutes = request.POST.get("duration_minutes", "1")
        duration_seconds = request.POST.get("duration_seconds", "0")
        
        try:
            duration_minutes = int(duration_minutes) if duration_minutes else 1
            duration_seconds = int(duration_seconds) if duration_seconds else 0
        except ValueError:
            context = {
                "idea": idea,
                "error": "Durée invalide.",
                "duration_minutes": duration_minutes,
                "duration_seconds": duration_seconds,
            }
            return render(request, "projects/script/fragments/step3.html", context)
        
        total_duration = duration_minutes * 60 + duration_seconds
        
        if total_duration <= 0:
            context = {
                "idea": idea,
                "error": "La durée doit être supérieure à 0.",
                "duration_minutes": duration_minutes,
                "duration_seconds": duration_seconds,
            }
            return render(request, "projects/script/fragments/step3.html", context)
        
        # Sauvegarde en session
        script_data = request.session.get(session_key, {})
        script_data['duration_minutes'] = duration_minutes
        script_data['duration_seconds'] = duration_seconds
        script_data['total_duration'] = total_duration
        request.session[session_key] = script_data
        
        # Passage étape 4
        return render(request, "projects/script/fragments/step4.html", {"idea": idea})
    else:
        # GET : afficher le fragment initial
        return render(request, "projects/script/fragments/step3.html", {"idea": idea})


@login_required
def script_step4(request, idea_pk):
    """
    Étape 4 - Choix du format et génération du script
    Sauvegarde le format et génère le script final
    """
    idea = get_object_or_404(Idea, pk=idea_pk, user=request.user)
    session_key = f'script_data_{idea_pk}'

    if request.method == "POST":
        script_target = request.POST.get("script_target", "").strip()
        context = {
            "idea": idea,
            "script_target": script_target,
        }

        if not script_target:
            context["error"] = "Merci de décrire le public cible ."
            return render(request, "projects/script/fragments/step4.html", context)

        # Sauvegarde en session
        script_data = request.session.get(session_key, {})
        script_data['script_target'] = script_target
        request.session[session_key] = script_data

        # Passage étape 5
        return render(request, "projects/script/fragments/step5.html", {"idea": idea})
    else:
        # GET : afficher le fragment initial
        return render(request, "projects/script/fragments/step4.html", {"idea": idea})
    

@login_required
def script_step5(request, idea_pk):
    """
    Étape 5 - Choix du format et génération du script
    Sauvegarde le format et génère le script final
    """
    idea = get_object_or_404(Idea, pk=idea_pk, user=request.user)
    session_key = f'script_data_{idea_pk}'
    
    if request.method == "POST":
        format_text = request.POST.get("format", "").strip()
        context = {
            "idea": idea,
            "format": format_text,
        }
        
        if not format_text:
            context["error"] = "Merci de décrire le format ou de laisser l'IA décider."
            return render(request, "projects/script/fragments/step5.html", context)
        
        # Récupérer toutes les données de session
        script_data = request.session.get(session_key, {})
        script_data['format'] = format_text
        
        # Extraire les données pour créer le script
        tone = script_data.get('tone', 'serious')
        total_duration = script_data.get('total_duration', 60)
        date_str = script_data.get('date')
        script_target = script_data.get('script_target')

        # Conversion de la date
        if date_str:
            try:
                from datetime import datetime
                target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                target_date = timezone.now().date()
        else:
            target_date = timezone.now().date()
        
        # Génération du script via API
        script_content = fetch_script_from_api(request.user, total_duration, format_text, idea, tone, script_target)
        if not script_content:
            script_content = "Script par défaut car erreur API"
        
        # Création du script en base
        script = idea.scripts.create(
            tone=tone,
            duration=total_duration,
            format=format_text,
            content=script_content,
            date=target_date,
            script_target=script_target
        )
        
        # Nettoyage de la session
        del request.session[session_key]
        
        # Retour du résultat
        return render(request, "projects/script/fragments/result.html", {
            "idea": idea,
            "script": script,
        })
    else:
        # GET : afficher le fragment initial
        return render(request, "projects/script/fragments/step5.html", {"idea": idea})


@login_required
def script_calendar(request):
    """
    Affiche un calendrier des scripts de l'utilisateur.
    """
    user = request.user
    today = timezone.now().date()
    days = [today + timedelta(days=i) for i in range(5)]

    # Récupérer tous les scripts de l'utilisateur pour les 5 prochains jours
    scripts = Script.objects.filter(idea__user=user, date__in=days)

    # Regrouper les scripts par date
    scripts_by_date = {d: [] for d in days}
    for script in scripts:
        scripts_by_date.setdefault(script.date, []).append(script)

    # Pour chaque jour, compter les scripts
    days_info = []
    for d in days:
        scripts_list = scripts_by_date.get(d, [])
        days_info.append({
            'date': d,
            'scripts': scripts_list,
            'count': len(scripts_list),
        })

    # Si requête HTMX avec ?date=YYYY-MM-DD, afficher la liste des scripts de ce jour
    selected_date = request.GET.get('date')
    if selected_date:
        try:
            selected_date_obj = dt_date.fromisoformat(selected_date)
        except Exception:
            selected_date_obj = today
        scripts_for_day = scripts_by_date.get(selected_date_obj, [])
        return render(request, 'projects/_calendar_day_scripts.html', {
            'date': selected_date_obj,
            'scripts': scripts_for_day,
        })

    return render(request, 'projects/calendar.html', {
        'days_info': days_info,
        'today': today,
    })

@login_required
def scripts_by_day(request, date):
    """
    Affiche la liste des scripts pour une date donnée, pour l'utilisateur connecté.
    """
    target_date = dt_date.fromisoformat(date)
    scripts = Script.objects.filter(idea__user=request.user, date=target_date).select_related('idea')
    return render(request, 'projects/scripts_by_day.html', {
        'scripts': scripts,
        'date': target_date,
    })

@login_required
def idea_next(request):
    """Vue pour afficher la prochaine idée disponible"""
    remaining_ideas = request.session.get('remaining_ideas', [])

    if remaining_ideas:
        next_idea_pk = remaining_ideas.pop(0)  # Récupérer la prochaine idée
        request.session['remaining_ideas'] = remaining_ideas  # Mettre à jour la session

        return redirect('projects:idea_detail', pk=next_idea_pk)

    # Si aucune idée restante, rediriger vers la création d'une nouvelle idée
    return redirect('projects:idea_create')
