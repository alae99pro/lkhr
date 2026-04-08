from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.core.validators import MinValueValidator
import uuid

User = get_user_model()


class Prospect(models.Model):
    TYPE_CHOICES = [
        ('particulier', 'Particulier'),
        ('professionnel', 'Professionnel'),
    ]
    STATUS_CHOICES = [
        ('prospect', 'Prospect'),
        ('qualifie', 'Qualifié'),
        ('client', 'Client'),
        ('inactif', 'Inactif'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100, blank=True)
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=20, blank=True)
    entreprise = models.CharField(max_length=150, blank=True)
    type_client = models.CharField(max_length=20, choices=TYPE_CHOICES, default='particulier')
    statut = models.CharField(max_length=20, choices=STATUS_CHOICES, default='prospect')
    consentement_rgpd = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    commercial = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='prospects', verbose_name='Commercial assigné'
    )
    notes = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Prospect / Client'
        verbose_name_plural = 'Prospects / Clients'
        ordering = ['-date_creation']

    def __str__(self):
        return f"{self.prenom} {self.nom}".strip()

    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}".strip()


class Opportunite(models.Model):
    STATUT_CHOICES = [
        ('qualification', 'Qualification'),
        ('proposition', 'Proposition'),
        ('negociation', 'Négociation'),
        ('gagnee', 'Gagnée'),
        ('perdue', 'Perdue'),
    ]
    PRIORITE_CHOICES = [
        ('faible', 'Faible'),
        ('moyenne', 'Moyenne'),
        ('haute', 'Haute'),
        ('critique', 'Critique'),
    ]
    TRANSITIONS_VALIDES = {
        'qualification': ['proposition', 'perdue'],
        'proposition': ['negociation', 'gagnee', 'perdue'],
        'negociation': ['gagnee', 'perdue'],
        'gagnee': [],
        'perdue': ['qualification'],
    }

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    titre = models.CharField(max_length=200)
    prospect = models.ForeignKey(
        Prospect, on_delete=models.CASCADE, related_name='opportunites'
    )
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='qualification')
    priorite = models.CharField(max_length=10, choices=PRIORITE_CHOICES, default='moyenne')
    montant_estime = models.DecimalField(
        max_digits=12, decimal_places=2,
        validators=[MinValueValidator(0)], default=0
    )
    probabilite = models.IntegerField(default=20, help_text='Probabilité de clôture en %')
    date_cloture_prevue = models.DateField(null=True, blank=True)
    commercial = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='opportunites'
    )
    description = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Opportunité'
        verbose_name_plural = 'Opportunités'
        ordering = ['-date_creation']

    def __str__(self):
        return f"{self.titre} – {self.prospect.nom_complet}"

    @property
    def montant_pondere(self):
        return self.montant_estime * self.probabilite / 100

    @property
    def est_en_retard(self):
        if self.date_cloture_prevue and self.statut not in ('gagnee', 'perdue'):
            return self.date_cloture_prevue < timezone.now().date()
        return False

    def peut_transitionner_vers(self, nouveau_statut):
        return nouveau_statut in self.TRANSITIONS_VALIDES.get(self.statut, [])


class Devis(models.Model):
    STATUT_CHOICES = [
        ('brouillon', 'Brouillon'),
        ('envoye', 'Envoyé'),
        ('accepte', 'Accepté'),
        ('refuse', 'Refusé'),
        ('expire', 'Expiré'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reference = models.CharField(max_length=50, unique=True, blank=True)
    opportunite = models.ForeignKey(
        Opportunite, on_delete=models.CASCADE, related_name='devis'
    )
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='brouillon')
    date_emission = models.DateField(default=timezone.now)
    date_validite = models.DateField(null=True, blank=True)
    taux_tva = models.DecimalField(max_digits=5, decimal_places=2, default=20.00)
    remise_globale = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    notes = models.TextField(blank=True)
    conditions_paiement = models.CharField(max_length=200, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    cree_par = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='devis_crees'
    )

    class Meta:
        verbose_name = 'Devis'
        verbose_name_plural = 'Devis'
        ordering = ['-date_creation']

    def save(self, *args, **kwargs):
        if not self.reference:
            count = Devis.objects.count() + 1
            self.reference = f"DEV-{timezone.now().year}-{count:04d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.reference} – {self.opportunite.titre}"

    @property
    def sous_total_ht(self):
        return sum(l.total_ht for l in self.lignes.all())

    @property
    def montant_remise(self):
        return self.sous_total_ht * self.remise_globale / 100

    @property
    def total_ht(self):
        return self.sous_total_ht - self.montant_remise

    @property
    def montant_tva(self):
        return self.total_ht * self.taux_tva / 100

    @property
    def total_ttc(self):
        return self.total_ht + self.montant_tva

    @property
    def est_expire(self):
        if self.date_validite:
            return self.date_validite < timezone.now().date()
        return False


class LigneDevis(models.Model):
    devis = models.ForeignKey(Devis, on_delete=models.CASCADE, related_name='lignes')
    designation = models.CharField(max_length=300)
    description = models.TextField(blank=True)
    quantite = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    prix_unitaire_ht = models.DecimalField(max_digits=12, decimal_places=2)
    remise = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    ordre = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['ordre']

    def __str__(self):
        return f"{self.designation} x{self.quantite}"

    @property
    def total_ht(self):
        return self.quantite * self.prix_unitaire_ht * (1 - self.remise / 100)


class Interaction(models.Model):
    TYPE_CHOICES = [
        ('appel', 'Appel téléphonique'),
        ('email', 'Email'),
        ('reunion', 'Réunion'),
        ('demo', 'Démonstration'),
        ('autre', 'Autre'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    prospect = models.ForeignKey(
        Prospect, on_delete=models.CASCADE, related_name='interactions'
    )
    opportunite = models.ForeignKey(
        Opportunite, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='interactions'
    )
    type_interaction = models.CharField(max_length=20, choices=TYPE_CHOICES)
    titre = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    date_interaction = models.DateTimeField(default=timezone.now)
    duree_minutes = models.PositiveIntegerField(null=True, blank=True)
    commercial = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='interactions'
    )
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Interaction'
        verbose_name_plural = 'Interactions'
        ordering = ['-date_interaction']

    def __str__(self):
        return f"{self.get_type_interaction_display()} – {self.titre}"