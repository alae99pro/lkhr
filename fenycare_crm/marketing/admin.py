from django.contrib import admin
from .models import Campagne, EmailEnvoye, SequenceEmail, EmailSequence


class EmailEnvoyeInline(admin.TabularInline):
    model = EmailEnvoye
    extra = 0


class EmailSequenceInline(admin.TabularInline):
    model = EmailSequence
    extra = 1


@admin.register(Campagne)
class CampagneAdmin(admin.ModelAdmin):
    list_display = ("nom", "type_campagne", "statut", "segment", "emails_envoyes", "date_envoi")
    list_filter = ("statut", "type_campagne", "date_envoi")
    search_fields = ("nom", "description", "sujet", "segment")
    readonly_fields = ("created_at", "updated_at", "emails_envoyes", "emails_ouverts", "clics", "conversions")
    inlines = [EmailEnvoyeInline]


@admin.register(EmailEnvoye)
class EmailEnvoyeAdmin(admin.ModelAdmin):
    list_display = ("sujet", "client", "campagne", "statut", "date_envoi", "converti")
    list_filter = ("statut", "type_email", "date_envoi", "converti")
    search_fields = ("sujet", "client__nom", "client__prenom", "client__email", "campagne__nom")


@admin.register(SequenceEmail)
class SequenceEmailAdmin(admin.ModelAdmin):
    list_display = ("nom", "type_sequence", "actif", "updated_at")
    inlines = [EmailSequenceInline]


@admin.register(EmailSequence)
class EmailSequenceAdmin(admin.ModelAdmin):
    list_display = ("sequence", "ordre", "delai_jours", "sujet", "actif")
