from django import forms
from .models import Script

class ScriptStepForm(forms.Form):
    date = forms.DateField(
        required=False,
        label="Date cible",
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    tone = forms.ChoiceField(
        choices=Script.TONE_CHOICES,
        required=False,
        label="Choisissez le ton"
    )
    duration_minutes = forms.IntegerField(
        min_value=0,
        max_value=59,
        initial=1,
        required=False,
        label="Minutes"
    )
    duration_seconds = forms.IntegerField(
        min_value=0,
        max_value=50,
        initial=0,
        required=False,
        label="Secondes"
    )
    format = forms.CharField(
        max_length=200,
        required=False,
        label="Décrivez le format souhaité",
        widget=forms.TextInput(attrs={
            'placeholder': 'Ex: Une vidéo avec des animations dynamiques et des transitions rapides...',
            'class': 'w-full px-4 py-3 rounded-lg border-2 border-gray-300 focus:border-blue-500 focus:outline-none'
        })
    )
    script_target = forms.CharField(
        max_length=200,
        required=False,
        label="Décrivez le public cible",
        widget=forms.TextInput(attrs={
            'placeholder': 'Ex: Adolescents intéressés par la technologie...',
            'class': 'w-full px-4 py-3 rounded-lg border-2 border-gray-300 focus:border-blue-500 focus:outline-none'
        })
    )

    remark = forms.CharField(
        widget=forms.Textarea,
        required=False,
        label="Ajoutez une remarque"
    )
    step = forms.IntegerField(widget=forms.HiddenInput(), initial=1)

    def get_total_duration(self):
        """Retourne la durée totale en secondes"""
        minutes = self.cleaned_data.get('duration_minutes', 0) or 0
        seconds = self.cleaned_data.get('duration_seconds', 0) or 0
        return minutes * 60 + seconds
