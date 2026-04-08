from django import forms
from .models import Campagne, SequenceEmail, EmailSequence


class DateTimeLocalInput(forms.DateTimeInput):
    input_type = "datetime-local"


class CampagneForm(forms.ModelForm):
    class Meta:
        model = Campagne
        fields = ["nom", "type_campagne", "statut", "description", "date_envoi", "date_fin", "segment", "sujet", "contenu_html", "contenu_texte"]
        widgets = {
            "nom": forms.TextInput(attrs={"class": "form-control"}),
            "type_campagne": forms.Select(attrs={"class": "form-select"}),
            "statut": forms.Select(attrs={"class": "form-select"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "date_envoi": DateTimeLocalInput(attrs={"class": "form-control"}),
            "date_fin": DateTimeLocalInput(attrs={"class": "form-control"}),
            "segment": forms.TextInput(attrs={"class": "form-control"}),
            "sujet": forms.TextInput(attrs={"class": "form-control"}),
            "contenu_html": forms.Textarea(attrs={"class": "form-control", "rows": 8}),
            "contenu_texte": forms.Textarea(attrs={"class": "form-control", "rows": 6}),
        }


class SequenceEmailForm(forms.ModelForm):
    class Meta:
        model = SequenceEmail
        fields = ["nom", "type_sequence", "description", "actif"]
        widgets = {
            "nom": forms.TextInput(attrs={"class": "form-control"}),
            "type_sequence": forms.Select(attrs={"class": "form-select"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }


class EmailSequenceForm(forms.ModelForm):
    class Meta:
        model = EmailSequence
        fields = ["ordre", "delai_jours", "sujet", "contenu_html", "contenu_texte", "actif"]
        widgets = {
            "ordre": forms.NumberInput(attrs={"class": "form-control"}),
            "delai_jours": forms.NumberInput(attrs={"class": "form-control"}),
            "sujet": forms.TextInput(attrs={"class": "form-control"}),
            "contenu_html": forms.Textarea(attrs={"class": "form-control", "rows": 6}),
            "contenu_texte": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }


class CampagneSendForm(forms.Form):
    confirmer = forms.BooleanField(required=True)
