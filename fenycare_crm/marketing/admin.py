from django.contrib import admin
from .models import Campagne, Segment, Contact, Newsletter, EnvoiEmail, Lead, FormulaireLead


@admin.register(Segment)
class SegmentAdmin(admin.ModelAdmin):
    list_display = ['nom', 'nombre_contacts', 'cree_par', 'date_creation']
    search_fields = ['nom', 'description']
    readonly_fields = ['date_creation', 'date_modification']


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ['nom_complet', 'email', 'entreprise', 'statut', 'source', 'date_creation']
    list_filter = ['statut', 'segments']
    search_fields = ['prenom', 'nom', 'email', 'entreprise']
    filter_horizontal = ['segments']
    readonly_fields = ['date_creation', 'date_modification']
"""
Marketing admin configuration
"""
from django.contrib import admin
from .models import Campagne, EmailEnvoye, SequenceEmail, EmailSequence


@admin.register(Campagne)
class CampagneAdmin(admin.ModelAdmin):
    list_display = ['nom', 'type_campagne', 'statut', 'date_debut', 'date_fin', 'budget', 'cree_par']
    list_filter = ['statut', 'type_campagne']
    search_fields = ['nom', 'description']
    filter_horizontal = ['segments']
    readonly_fields = ['date_creation', 'date_modification']


@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    list_display = ['sujet', 'statut', 'campagne', 'expediteur_email', 'date_creation']
    list_filter = ['statut', 'campagne']
    search_fields = ['sujet', 'contenu_html']
    readonly_fields = ['date_creation', 'date_modification']


@admin.register(EnvoiEmail)
class EnvoiEmailAdmin(admin.ModelAdmin):
    list_display = ['newsletter', 'contact', 'statut', 'ouvert', 'clique', 'date_envoi']
    list_filter = ['statut', 'ouvert', 'clique']
    readonly_fields = ['date_envoi']


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ['nom_complet', 'email', 'entreprise', 'statut', 'source', 'score', 'date_creation']
    list_filter = ['statut', 'source', 'campagne']
    search_fields = ['prenom', 'nom', 'email', 'entreprise']
    readonly_fields = ['date_creation', 'date_modification']


@admin.register(FormulaireLead)
class FormulaireLeadAdmin(admin.ModelAdmin):
    list_display = ['nom', 'campagne', 'actif', 'nombre_soumissions', 'date_creation']
    list_filter = ['actif', 'campagne']
    readonly_fields = ['date_creation', 'nombre_soumissions']
    list_display = ['nom', 'type_campagne', 'statut', 'emails_envoyes', 'taux_ouverture', 'taux_clic', 'date_envoi']
    list_filter = ['statut', 'type_campagne', 'date_envoi']
    search_fields = ['nom', 'description', 'sujet']
    readonly_fields = ['created_at', 'updated_at', 'emails_envoyes', 'emails_ouverts', 'clics', 'conversions']
    
    def taux_ouverture(self, obj):
        return f"{obj.taux_ouverture:.2f}%"
    taux_ouverture.short_description = 'Taux ouverture'
    
    def taux_clic(self, obj):
        return f"{obj.taux_clic:.2f}%"
    taux_clic.short_description = 'Taux clic'


@admin.register(EmailEnvoye)
class EmailEnvoyeAdmin(admin.ModelAdmin):
    list_display = ['sujet', 'client', 'type_email', 'statut', 'date_envoi']
    list_filter = ['statut', 'type_email', 'date_envoi']
    search_fields = ['sujet', 'client__email', 'client__nom']
    readonly_fields = ['created_at']
    date_hierarchy = 'date_envoi'


class EmailSequenceInline(admin.TabularInline):
    model = EmailSequence
    extra = 1


@admin.register(SequenceEmail)
class SequenceEmailAdmin(admin.ModelAdmin):
    list_display = ['nom', 'type_sequence', 'actif', 'created_at']
    list_filter = ['type_sequence', 'actif']
    search_fields = ['nom', 'description']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [EmailSequenceInline]
