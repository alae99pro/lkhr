from django.db import models
from django.utils import timezone
from crm.models import Client


class Campagne(models.Model):
    TYPE_CAMPAGNE = [
        ("newsletter", "Newsletter"),
        ("promotion", "Promotion"),
        ("relance", "Relance"),
        ("bienvenue", "Bienvenue"),
        ("reactivation", "Réactivation"),
        ("autre", "Autre"),
    ]
    STATUT_CHOICES = [
        ("brouillon", "Brouillon"),
        ("planifiee", "Planifiée"),
        ("active", "Active"),
        ("terminee", "Terminée"),
        ("annulee", "Annulée"),
    ]
    nom = models.CharField(max_length=200)
    type_campagne = models.CharField(max_length=20, choices=TYPE_CAMPAGNE, default="newsletter")
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default="brouillon")
    description = models.TextField(blank=True)
    date_envoi = models.DateTimeField(null=True, blank=True)
    date_fin = models.DateTimeField(null=True, blank=True)
    segment = models.CharField(max_length=100, blank=True, help_text="particulier, professionnel, tags:vip, ville:Paris")
    sujet = models.CharField(max_length=200)
    contenu_html = models.TextField()
    contenu_texte = models.TextField(blank=True)
    emails_envoyes = models.PositiveIntegerField(default=0)
    emails_ouverts = models.PositiveIntegerField(default=0)
    clics = models.PositiveIntegerField(default=0)
    conversions = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.nom} ({self.get_statut_display()})"

    @property
    def taux_ouverture(self):
        return round((self.emails_ouverts / self.emails_envoyes) * 100, 2) if self.emails_envoyes else 0

    @property
    def taux_clic(self):
        return round((self.clics / self.emails_envoyes) * 100, 2) if self.emails_envoyes else 0

    def audience_queryset(self):
        qs = Client.objects.filter(actif=True)
        if not self.segment:
            return qs
        segment = self.segment.strip().lower()
        allowed_types = {choice[0] for choice in Client.TYPE_CLIENT}
        if segment in allowed_types:
            return qs.filter(type_client=segment)
        if segment.startswith("tags:"):
            return qs.filter(tags__icontains=segment.split(":", 1)[1].strip())
        if segment.startswith("ville:"):
            return qs.filter(ville__iexact=segment.split(":", 1)[1].strip())
        return qs

    def refresh_stats(self):
        emails = self.emails.all()
        self.emails_envoyes = emails.count()
        self.emails_ouverts = emails.filter(statut__in=["ouvert", "clique"]).count()
        self.clics = emails.filter(statut="clique").count()
        self.conversions = emails.filter(converti=True).count()
        self.save(update_fields=["emails_envoyes", "emails_ouverts", "clics", "conversions", "updated_at"])


class EmailEnvoye(models.Model):
    TYPE_EMAIL = [("transactionnel", "Transactionnel"), ("marketing", "Marketing"), ("notification", "Notification")]
    STATUT_EMAIL = [("envoye", "Envoyé"), ("ouvert", "Ouvert"), ("clique", "Cliqué"), ("erreur", "Erreur")]
    campagne = models.ForeignKey(Campagne, on_delete=models.SET_NULL, null=True, blank=True, related_name="emails")
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="emails_recus")
    type_email = models.CharField(max_length=20, choices=TYPE_EMAIL, default="marketing")
    statut = models.CharField(max_length=20, choices=STATUT_EMAIL, default="envoye")
    sujet = models.CharField(max_length=200)
    contenu = models.TextField()
    date_envoi = models.DateTimeField(default=timezone.now)
    date_ouverture = models.DateTimeField(null=True, blank=True)
    date_clic = models.DateTimeField(null=True, blank=True)
    converti = models.BooleanField(default=False)
    erreur = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_envoi"]

    def __str__(self):
        return f"{self.sujet} → {self.client.email}"


class SequenceEmail(models.Model):
    TYPE_SEQUENCE = [
        ("bienvenue", "Bienvenue"),
        ("panier_abandonne", "Panier abandonné"),
        ("nurturing", "Nurturing"),
        ("reactivation", "Réactivation"),
    ]
    nom = models.CharField(max_length=200)
    type_sequence = models.CharField(max_length=30, choices=TYPE_SEQUENCE)
    description = models.TextField(blank=True)
    actif = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nom


class EmailSequence(models.Model):
    sequence = models.ForeignKey(SequenceEmail, on_delete=models.CASCADE, related_name="emails")
    ordre = models.PositiveIntegerField(default=1)
    delai_jours = models.PositiveIntegerField(default=0)
    sujet = models.CharField(max_length=200)
    contenu_html = models.TextField()
    contenu_texte = models.TextField(blank=True)
    actif = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["sequence", "ordre"]
        unique_together = [("sequence", "ordre")]
