from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profil, Aliment,Signalement


class InscriptionForm(UserCreationForm):
    email = forms.EmailField(required=True)

    type_utilisateur = forms.ChoiceField(
        choices=Profil.TYPES,
        label="Type de compte"
    )

    telephone = forms.CharField(
        max_length=20,
        required=False
    )

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'type_utilisateur',
            'telephone',
            'password1',
            'password2'
        ]

    def clean_email(self):
        email = self.cleaned_data['email']

        if User.objects.filter(
            email__iexact=email
        ).exists():
            raise forms.ValidationError(
                "Cette adresse e-mail est déjà utilisée."
            )

        return email

from django.utils import timezone


class AlimentForm(forms.ModelForm):

    class Meta:
        model = Aliment

        fields = [
            'nom',
            'description',
            'image',
            'quantite',
            'prix',
            'type_offre',
            'date_limite',
            'conditions_conservation',
            'allergenes',
            'lieu_recuperation',
        ]

        labels = {
            'nom': "Nom de l'aliment",
            'description': "Description",
            'image': "Photo de l'aliment",
            'quantite': "Quantité disponible",
            'prix': "Prix en FCFA",
            'type_offre': "Type d'offre",
            'date_limite': "Date et heure limites",
            'conditions_conservation':
                "Conditions de conservation",
            'allergenes': "Allergènes",
            'lieu_recuperation':
                "Lieu de récupération",
        }

        widgets = {
            'description': forms.Textarea(
                attrs={'rows': 4}
            ),
            'date_limite': forms.DateTimeInput(
                attrs={'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M'
            ),
            'conditions_conservation':
                forms.Textarea(attrs={'rows': 3}),
        }

    def clean_date_limite(self):
        date = self.cleaned_data['date_limite']

        if date <= timezone.now():
            raise forms.ValidationError(
                "La date limite doit être dans le futur."
            )

        return date

    def clean(self):
        cleaned_data = super().clean()

        type_offre = cleaned_data.get('type_offre')
        prix = cleaned_data.get('prix')

        if type_offre == 'don' and prix is not None:
            if prix != 0:
                self.add_error(
                    'prix',
                    "Un don gratuit doit avoir un prix de 0 FCFA."
                )

        if type_offre == 'vente' and prix is not None:
            if prix <= 0:
                self.add_error(
                    'prix',
                    "Une vente doit avoir un prix supérieur à 0."
                )

        return cleaned_data
class ProfilCommercantForm(forms.ModelForm):

    class Meta:
        model = Profil

        fields = [
            'nom_boutique',
            'photo_boutique',
            'telephone',
            'telephone_whatsapp',
            'adresse',
            'description_boutique',
            'autoriser_contact',
        ]

        widgets = {
            'nom_boutique': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom de votre boutique'
            }),

            'telephone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Numéro de téléphone'
            }),

            'telephone_whatsapp': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex : +223 XXXXXXXX'
            }),

            'adresse': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Adresse de votre boutique'
            }),

            'description_boutique': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Présentez votre commerce...'
            }),
        }
class SignalementForm(forms.ModelForm):

    class Meta:
        model = Signalement

        fields = [
            'motif',
            'description'
        ]

        widgets = {
            'motif': forms.Select(
                attrs={'class': 'fs-report-input'}
            ),
            'description': forms.Textarea(
                attrs={
                    'class': 'fs-report-input',
                    'rows': 4,
                    'placeholder': 'Expliquez le problème rencontré...'
                }
            ),
        }