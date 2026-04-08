from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import uuid


class Opportunite(models.Model):
    STATUTS = [
        ('qualification', 'Qualification'),
        ('proposition', 'Proposition'),
        ('negociation', 'Négociation'),
        ('gagnee', 'Gagnée'),
        ('perdue', 'Perdue'),
    ]

    TRANSITIONS_AUTORISEES = {
        'qualification': ['proposition', 'perdue'],
        'proposition':   ['negociation', 'qualification', 'perdue'],
        'negociation':   ['gagnee', 'perdue', 'proposition'],
        'gagnee':        [],
        'perdue':        ['qualification'],
    }

    nom            = models.CharField(max_length=255)
    client         = models.ForeignKey(
        'crm.Client', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='opportunites'
    )
    prospect       = models.ForeignKey(
        'crm.Prospect', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='opportunites'
    )
    statut         = models.CharField(max_length=20, choices=STATUTS, default='qualification')
    montant        = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    probabilite    = models.PositiveIntegerField(default=50, help_text="Entre 0 et 100")
    date_cloture   = models.DateField(null=True, blank=True)
    commercial     = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    description    = models.TextField(blank=True)
    date_creation  = models.DateTimeField(auto_now_add=True)
    date_maj       = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Opportunité"
        ordering = ['-date_creation']

    def __str__(self):
        return self.nom

    @property
    def montant_pondere(self):
        return round(self.montant * self.probabilite / 100, 2)

    @property
    def est_en_retard(self):
        if self.date_cloture and self.statut not in ('gagnee', 'perdue'):
            return self.date_cloture < timezone.now().date()
        return False

    def peut_transitionner_vers(self, nouveau_statut):
        return nouveau_statut in self.TRANSITIONS_AUTORISEES.get(self.statut, [])


class Devis(models.Model):
    STATUTS = [
        ('brouillon', 'Brouillon'),
        ('envoye',    'Envoyé'),
        ('accepte',   'Accepté'),
        ('refuse',    'Refusé'),
        ('expire',    'Expiré'),
    ]

    reference      = models.CharField(max_length=50, unique=True, editable=False)
    opportunite    = models.ForeignKey(Opportunite, on_delete=models.CASCADE, related_name='devis')
    statut         = models.CharField(max_length=20, choices=STATUTS, default='brouillon')
    taux_tva       = models.DecimalField(max_digits=5, decimal_places=2, default=20.00)
    remise         = models.DecimalField(max_digits=5, decimal_places=2, default=0,
                                         help_text="Remise globale en %")
    date_emission  = models.DateField(auto_now_add=True)
    date_validite  = models.DateField(null=True, blank=True)
    notes          = models.TextField(blank=True)
    cree_par       = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    date_creation  = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Devis"
        verbose_name_plural = "Devis"
        ordering = ['-date_creation']

    def save(self, *args, **kwargs):
        if not self.reference:
            annee = timezone.now().year
            uid   = uuid.uuid4().hex[:6].upper()
            self.reference = f"DEV-{annee}-{uid}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.reference

    @property
    def sous_total_ht(self):
        return sum(ligne.total_ht for ligne in self.lignes.all())

    @property
    def montant_remise(self):
        return round(self.sous_total_ht * self.remise / 100, 2)

    @property
    def total_ht(self):
        return round(self.sous_total_ht - self.montant_remise, 2)

    @property
    def montant_tva(self):
        return round(self.total_ht * self.taux_tva / 100, 2)

    @property
    def total_ttc(self):
        return round(self.total_ht + self.montant_tva, 2)


class LigneDevis(models.Model):
    devis          = models.ForeignKey(Devis, on_delete=models.CASCADE, related_name='lignes')
    designation    = models.CharField(max_length=255)
    description    = models.TextField(blank=True)
    quantite       = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    prix_unitaire  = models.DecimalField(max_digits=10, decimal_places=2)
    ordre          = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['ordre', 'id']

    @property
    def total_ht(self):
        return round(self.quantite * self.prix_unitaire, 2)

    def __str__(self):
        return f"{self.designation} ({self.devis.reference})"


class InteractionCommerciale(models.Model):
    TYPES = [
        ('appel',        'Appel téléphonique'),
        ('email',        'Email'),
        ('reunion',      'Réunion'),
        ('demonstration','Démonstration'),
        ('autre',        'Autre'),
    ]

    opportunite  = models.ForeignKey(Opportunite, on_delete=models.CASCADE,
                                      related_name='interactions')
    type_interaction = models.CharField(max_length=20, choices=TYPES)
    titre        = models.CharField(max_length=255)
    description  = models.TextField(blank=True)
    date         = models.DateTimeField(default=timezone.now)
    auteur       = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        verbose_name = "Interaction commerciale"
        ordering = ['-date']

    def __str__(self):
        return f"{self.get_type_interaction_display()} — {self.titre}"