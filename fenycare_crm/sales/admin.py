from django.contrib import admin
from .models import Prospect, Opportunite, Devis, LigneDevis, Interaction


@admin.register(Prospect)
class ProspectAdmin(admin.ModelAdmin):
    list_display = ['nom_complet', 'email', 'entreprise', 'statut', 'type_client', 'commercial', 'date_creation']
    list_filter = ['statut', 'type_client', 'commercial']
    search_fields = ['nom', 'prenom', 'email', 'entreprise']
    ordering = ['-date_creation']


class LigneDevisInline(admin.TabularInline):
    model = LigneDevis
    extra = 1


@admin.register(Opportunite)
class OpportuniteAdmin(admin.ModelAdmin):
    list_display = ['titre', 'prospect', 'statut', 'priorite', 'montant_estime', 'probabilite', 'date_cloture_prevue', 'commercial']
    list_filter = ['statut', 'priorite', 'commercial']
    search_fields = ['titre', 'prospect__nom']
    ordering = ['-date_creation']


@admin.register(Devis)
class DevisAdmin(admin.ModelAdmin):
    list_display = ['reference', 'opportunite', 'statut', 'date_emission', 'date_validite', 'cree_par']
    list_filter = ['statut']
    search_fields = ['reference', 'opportunite__titre']
    inlines = [LigneDevisInline]


@admin.register(Interaction)
class InteractionAdmin(admin.ModelAdmin):
    list_display = ['titre', 'prospect', 'type_interaction', 'date_interaction', 'commercial']
    list_filter = ['type_interaction', 'commercial']
    search_fields = ['titre', 'prospect__nom']