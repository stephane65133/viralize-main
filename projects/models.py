from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Idea(models.Model):
    """
    Une idée appartenant à un utilisateur.
    Une idée peut avoir plusieurs scripts associés.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='ideas'
    )
    text = models.TextField(
        help_text="Texte de l'idée générée par l'IA"
    )
    title = models.CharField(
        max_length=255,
        blank=True,
        help_text="Titre optionnel de l'idée"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']  # les idées les plus récentes en premier

    def __str__(self):
        # on tronque pour l’affichage
        return self.text[:50] + ('…' if len(self.text) > 50 else '')


class Script(models.Model):
    """
    Un script complet généré à partir d'une idée.
    Une idée peut avoir plusieurs scripts avec différents tons, durées, formats.
    """
    TONE_CHOICES = [
        ('serious', 'Sérieux'),
        ('inpiring', 'Inspirant'),
        ('humorous', 'Humoristique'),
        ('educational', 'Éducatif'),
        ('dramatic', 'Dramatique'),
        ('narrative', 'Narratif'),
        ('mysterious', 'Mystérieux'),
        ('motivating', 'Motivant'),
    ]
    FORMAT_CHOICES = [
        ('storytelling','Storytelling'),
        ('facecam','Facecam'),
        ('sketch','Sketch'),
        ('dynamic','Montage dynamique'),
        ('podcast','Podcast')

    ]
    idea = models.ForeignKey(
        Idea,
        on_delete=models.CASCADE,
        related_name='scripts',
        help_text="Idée parente de ce script"
    )
    script_target = models.TextField(
        help_text="Cible du script (ex : jeunes adultes, entrepreneurs, passionnés de tech)",
        blank=True
    )
    tone = models.CharField(
        max_length=50,
        choices=TONE_CHOICES,
        help_text="Ton du script (ex : sérieux, inspirant, humoristique)"
    )
    duration = models.PositiveIntegerField(
        default=10,
        help_text="Durée du script en secondes"
    )
    format = models.TextField(
        help_text="Format du script (peut être personnalisé ou 'selection_ia' pour laisser l'IA décider)"
    )
    content = models.TextField(
        help_text="Contenu complet du script généré"
    )
    date = models.DateField(
        help_text="Date cible pour ce script",
        db_index=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', '-created_at']  # d'abord par date puis par date de création

    def __str__(self):
        minutes = self.duration // 60
        seconds = self.duration % 60
        duration_str = f"{minutes:02d}:{seconds:02d}"
        return (
            f"Script #{self.pk} – {self.get_tone_display()} – "
            f"{duration_str} – {self.date}"
        )

    def get_duration_display(self):
        """Retourne la durée au format MM:SS"""
        minutes = self.duration // 60
        seconds = self.duration % 60
        return f"{minutes:02d}:{seconds:02d}"
