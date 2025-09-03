from django.urls import path
from . import views

app_name = 'projects'

urlpatterns = [
    # Liste paginée de toutes les idées de l'utilisateur connecté
    path('', views.idea_list, name='list'),
    # Détail d'une idée (chargé en full ou en fragment HTMX)
    path('idea/<int:pk>/', views.idea_detail, name='idea_detail'),
    # Création d'une nouvelle idée
    path('idea/create/', views.idea_create, name='idea_create'),
    # Affichage de l'idée suivante (parmi celles déjà générées)
    path('idea/next/', views.idea_next, name='idea_next'),
    
    # URLs pour la création de script étape par étape HTMX
    path('script/<int:idea_pk>/step1/', views.script_step1, name='script_step1'),
    path('script/<int:idea_pk>/step2/', views.script_step2, name='script_step2'),
    path('script/<int:idea_pk>/step3/', views.script_step3, name='script_step3'),
    path('script/<int:idea_pk>/step4/', views.script_step4, name='script_step4'),
    path('script/<int:idea_pk>/step5/', views.script_step5, name='script_step5'),

    # Page principale de création de script
    path('script/<int:idea_pk>/', views.script_home, name='script_create'),
    
    # Vue calendrier (qui affiche maintenant les scripts)
    path('calendar/', views.script_calendar, name='calendar'),
    # Page des scripts d'un jour donné
    path('scripts/<date>/', views.scripts_by_day, name='scripts_by_day'),
]
