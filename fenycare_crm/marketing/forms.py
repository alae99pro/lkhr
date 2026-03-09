from django import forms
from .models import Campagne, Segment, Contact, Newsletter, Lead, FormulaireLead
"""
Marketing forms
"""
from django import forms
from .models import Campagne


class CampagneForm(forms.ModelForm):
    class Meta:
        model = Campagne
        fields = ['nom', 'description', 'type_campagne', 'statut', 'segments',
                  'date_debut', 'date_fin', 'budget', 'objectif']
        widgets = {
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom de la campagne'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Description de la campagne'
            }),
            'type_campagne': forms.Select(attrs={'class': 'form-control'}),
            'statut': forms.Select(attrs={'class': 'form-control'}),
            'segments': forms.SelectMultiple(attrs={'class': 'form-control'}),
            'date_debut': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
            'date_fin': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
            'budget': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0.00'
            }),
            'objectif': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Objectif de la campagne'
            }),
        }


class SegmentForm(forms.ModelForm):
    class Meta:
        model = Segment
        fields = ['nom', 'description', 'criteres']
        widgets = {
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom du segment'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Description du segment'
            }),
            'criteres': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '{"statut": "actif", "source": "web"}'
            }),
        }


class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ['prenom', 'nom', 'email', 'telephone', 'entreprise',
                  'poste', 'statut', 'segments', 'source', 'notes']
        widgets = {
            'prenom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Prénom'
            }),
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'email@exemple.com'
            }),
            'telephone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+33 6 00 00 00 00'
            }),
            'entreprise': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom de l\'entreprise'
            }),
            'poste': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Poste occupé'
            }),
            'statut': forms.Select(attrs={'class': 'form-control'}),
            'segments': forms.SelectMultiple(attrs={'class': 'form-control'}),
            'source': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Source d\'acquisition'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Notes supplémentaires'
            }),
        }


class NewsletterForm(forms.ModelForm):
    class Meta:
        model = Newsletter
        fields = ['sujet', 'contenu_html', 'contenu_texte', 'statut',
                  'campagne', 'expediteur_nom', 'expediteur_email']
        widgets = {
            'sujet': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Objet de l\'email'
            }),
            'contenu_html': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 10,
                'placeholder': '<h1>Bonjour {{prenom}}</h1><p>Votre message ici...</p>'
            }),
            'contenu_texte': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Version texte de l\'email'
            }),
            'statut': forms.Select(attrs={'class': 'form-control'}),
            'campagne': forms.Select(attrs={'class': 'form-control'}),
            'expediteur_nom': forms.TextInput(attrs={'class': 'form-control'}),
            'expediteur_email': forms.EmailInput(attrs={'class': 'form-control'}),
        }


class LeadForm(forms.ModelForm):
    class Meta:
        model = Lead
        fields = ['prenom', 'nom', 'email', 'telephone', 'entreprise',
                  'poste', 'statut', 'source', 'campagne', 'message',
                  'score', 'assigne_a', 'notes']
        widgets = {
            'prenom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Prénom'
            }),
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'email@exemple.com'
            }),
            'telephone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+33 6 00 00 00 00'
            }),
            'entreprise': forms.TextInput(attrs={'class': 'form-control'}),
            'poste': forms.TextInput(attrs={'class': 'form-control'}),
            'statut': forms.Select(attrs={'class': 'form-control'}),
            'source': forms.Select(attrs={'class': 'form-control'}),
            'campagne': forms.Select(attrs={'class': 'form-control'}),
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
            'score': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'max': 100
            }),
            'assigne_a': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }


class FormulaireLeadForm(forms.ModelForm):
    class Meta:
        model = FormulaireLead
        fields = ['nom', 'description', 'campagne', 'actif']
        widgets = {
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom du formulaire'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
            'campagne': forms.Select(attrs={'class': 'form-control'}),
            'actif': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class LeadPublicForm(forms.Form):
    """Formulaire public de capture de lead"""
    prenom = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom *'})
    )
    nom = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom *'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email *'})
    )
    telephone = forms.CharField(
        max_length=20, required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Téléphone'})
    )
    entreprise = forms.CharField(
        max_length=200, required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Entreprise'})
    )
    message = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Votre message'})
    )
        fields = [
            'nom', 'type_campagne', 'statut', 'description',
            'date_envoi', 'date_fin', 'segment',
            'sujet', 'contenu_html', 'contenu_texte'
        ]
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'type_campagne': forms.Select(attrs={'class': 'form-select'}),
            'statut': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'date_envoi': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'date_fin': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'segment': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'particuliers, professionnels...'}),
            'sujet': forms.TextInput(attrs={'class': 'form-control'}),
            'contenu_html': forms.Textarea(attrs={'class': 'form-control', 'rows': 10}),
            'contenu_texte': forms.Textarea(attrs={'class': 'form-control', 'rows': 8}),
        }
