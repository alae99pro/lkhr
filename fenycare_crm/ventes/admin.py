from django.contrib import admin
from .models import Opportunite, Devis, LigneDevis, InteractionCommerciale


class LigneDevisInline(admin.TabularInline):
    model  = LigneDevis
    extra  = 1
    fields = ['designation', 'quantite', 'prix_unitaire', 'ordre']


class InteractionInline(admin.TabularInline):
    model  = InteractionCommerciale
    extra  = 0
    fields = ['type_interaction', 'titre', 'date', 'auteur']
    readonly_fields = ['date']


@admin.register(Opportunite)
class OpportuniteAdmin(admin.ModelAdmin):
    list_display   = ['nom', 'statut', 'montant', 'probabilite', 'commercial',
                      'date_cloture', 'est_en_retard']
    list_filter    = ['statut', 'commercial']
    search_fields  = ['nom', 'client__nom', 'prospect__nom']
    inlines        = [InteractionInline]
    readonly_fields = ['montant_pondere', 'date_creation', 'date_maj']


@admin.register(Devis)
class DevisAdmin(admin.ModelAdmin):
    list_display  = ['reference', 'opportunite', 'statut', 'total_ttc', 'date_emission']
    list_filter   = ['statut']
    search_fields = ['reference', 'opportunite__nom']
    inlines       = [LigneDevisInline]
    readonly_fields = ['reference', 'date_creation']


@admin.register(InteractionCommerciale)
class InteractionAdmin(admin.ModelAdmin):
    list_display  = ['titre', 'type_interaction', 'opportunite', 'auteur', 'date']
    list_filter   = ['type_interaction']
    search_fields = ['titre', 'opportunite__nom']