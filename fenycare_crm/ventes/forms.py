from django import forms
from .models import Opportunite, Devis, LigneDevis, InteractionCommerciale


class OpportuniteForm(forms.ModelForm):
    class Meta:
        model  = Opportunite
        fields = ['nom', 'client', 'prospect', 'statut', 'montant',
                  'probabilite', 'date_cloture', 'commercial', 'description']
        widgets = {
            'date_cloture': forms.DateInput(attrs={'type': 'date'}),
            'description':  forms.Textarea(attrs={'rows': 3}),
            'probabilite':  forms.NumberInput(attrs={'min': 0, 'max': 100}),
        }


class TransitionStatutForm(forms.Form):
    nouveau_statut = forms.ChoiceField(choices=Opportunite.STATUTS)

    def __init__(self, *args, opportunite=None, **kwargs):
        super().__init__(*args, **kwargs)
        if opportunite:
            transitions = opportunite.TRANSITIONS_AUTORISEES.get(opportunite.statut, [])
            self.fields['nouveau_statut'].choices = [
                (s, label) for s, label in Opportunite.STATUTS if s in transitions
            ]


class DevisForm(forms.ModelForm):
    class Meta:
        model  = Devis
        fields = ['statut', 'taux_tva', 'remise', 'date_validite', 'notes']
        widgets = {
            'date_validite': forms.DateInput(attrs={'type': 'date'}),
            'notes':         forms.Textarea(attrs={'rows': 3}),
        }


class LigneDevisForm(forms.ModelForm):
    class Meta:
        model  = LigneDevis
        fields = ['designation', 'description', 'quantite', 'prix_unitaire', 'ordre']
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
        model  = InteractionCommerciale
        fields = ['type_interaction', 'titre', 'description', 'date']
        widgets = {
            'date':        forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }