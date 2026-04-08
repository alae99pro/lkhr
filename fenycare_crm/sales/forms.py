from django import forms
from .models import Opportunite, Devis, LigneDevis, Interaction, Prospect


class ProspectForm(forms.ModelForm):
    class Meta:
        model = Prospect
        fields = [
            'nom', 'prenom', 'email', 'telephone', 'entreprise',
            'type_client', 'statut', 'consentement_rgpd', 'commercial', 'notes'
        ]
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
        }


class OpportuniteForm(forms.ModelForm):
    class Meta:
        model = Opportunite
        fields = [
            'titre', 'prospect', 'statut', 'priorite', 'montant_estime',
            'probabilite', 'date_cloture_prevue', 'commercial', 'description'
        ]
        widgets = {
            'date_cloture_prevue': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
            'probabilite': forms.NumberInput(attrs={'min': 0, 'max': 100}),
        }


class DevisForm(forms.ModelForm):
    class Meta:
        model = Devis
        fields = [
            'opportunite', 'statut', 'date_emission', 'date_validite',
            'taux_tva', 'remise_globale', 'notes', 'conditions_paiement'
        ]
        widgets = {
            'date_emission': forms.DateInput(attrs={'type': 'date'}),
            'date_validite': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }


class LigneDevisForm(forms.ModelForm):
    class Meta:
        model = LigneDevis
        fields = ['designation', 'description', 'quantite', 'prix_unitaire_ht', 'remise', 'ordre']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 2}),
        }


LigneDevisFormSet = forms.inlineformset_factory(
    Devis, LigneDevis,
    form=LigneDevisForm,
    extra=1,
    can_delete=True,
)


class InteractionForm(forms.ModelForm):
    class Meta:
        model = Interaction
        fields = [
            'prospect', 'opportunite', 'type_interaction', 'titre',
            'description', 'date_interaction', 'duree_minutes', 'commercial'
        ]
        widgets = {
            'date_interaction': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class TransitionStatutForm(forms.Form):
    nouveau_statut = forms.ChoiceField(choices=Opportunite.STATUT_CHOICES)
    commentaire = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 2})
    )