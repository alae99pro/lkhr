from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Segment(models.Model):
    """Segment de contacts pour cibler les campagnes"""
    nom = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    criteres = models.JSONField(default=dict, blank=True, help_text="Critères de segmentation JSON")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    cree_par = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='segments')

    class Meta:
        verbose_name = "Segment"
        verbose_name_plural = "Segments"
        ordering = ['-date_creation']

    def __str__(self):
        return self.nom

    def nombre_contacts(self):
        return self.contacts.count()


class Contact(models.Model):
    """Contact marketing (prospect ou client)"""
    STATUT_CHOICES = [
        ('actif', 'Actif'),
        ('inactif', 'Inactif'),
        ('desabonne', 'Désabonné'),
        ('bloque', 'Bloqué'),
    ]

    prenom = models.CharField(max_length=100)
    nom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=20, blank=True)
    entreprise = models.CharField(max_length=200, blank=True)
    poste = models.CharField(max_length=200, blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='actif')
    segments = models.ManyToManyField(Segment, blank=True, related_name='contacts')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    source = models.CharField(max_length=100, blank=True, help_text="Source d'acquisition")
    notes = models.TextField(blank=True)

    class Meta:
        verbose_name = "Contact"
        verbose_name_plural = "Contacts"
        ordering = ['-date_creation']

    def __str__(self):
        return f"{self.prenom} {self.nom} <{self.email}>"

    def nom_complet(self):
        return f"{self.prenom} {self.nom}"
"""
Marketing models - Campagnes, Emails, Statistiques
"""
from django.db import models
from django.utils import timezone
from crm.models import Client


class Campagne(models.Model):
    """Campagne marketing"""
    TYPE_CHOICES = [
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('reseaux_sociaux', 'Réseaux sociaux'),
        ('display', 'Display'),
        ('autre', 'Autre'),
    ]

    STATUT_CHOICES = [
        ('brouillon', 'Brouillon'),
        ('planifiee', 'Planifiée'),
        ('en_cours', 'En cours'),
        ('terminee', 'Terminée'),
        ('annulee', 'Annulée'),
    ]

    nom = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    type_campagne = models.CharField(max_length=30, choices=TYPE_CHOICES, default='email')
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='brouillon')
    segments = models.ManyToManyField(Segment, blank=True, related_name='campagnes')
    date_debut = models.DateTimeField(null=True, blank=True)
    date_fin = models.DateTimeField(null=True, blank=True)
    budget = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    objectif = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    cree_par = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='campagnes')

    class Meta:
        verbose_name = "Campagne"
        verbose_name_plural = "Campagnes"
        ordering = ['-date_creation']

    def __str__(self):
        return self.nom

    def nombre_destinataires(self):
        total = 0
        for segment in self.segments.all():
            total += segment.nombre_contacts()
        return total

    def taux_ouverture(self):
        emails = self.emails.filter(statut='envoye')
        if not emails.exists():
            return 0
        ouverts = emails.filter(ouvert=True).count()
        return round((ouverts / emails.count()) * 100, 1)

    def taux_clic(self):
        emails = self.emails.filter(statut='envoye')
        if not emails.exists():
            return 0
        cliques = emails.filter(clique=True).count()
        return round((cliques / emails.count()) * 100, 1)


class Newsletter(models.Model):
    """Template d'email / newsletter"""
    STATUT_CHOICES = [
        ('brouillon', 'Brouillon'),
        ('pret', 'Prêt à envoyer'),
        ('envoye', 'Envoyé'),
    ]

    sujet = models.CharField(max_length=300)
    contenu_html = models.TextField(help_text="Contenu HTML de l'email")
    contenu_texte = models.TextField(blank=True, help_text="Version texte de l'email")
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='brouillon')
    campagne = models.ForeignKey(Campagne, on_delete=models.SET_NULL, null=True, blank=True, related_name='newsletters')
    expediteur_nom = models.CharField(max_length=100, default='FenyCare')
    expediteur_email = models.EmailField(default='marketing@fenycare.com')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    date_envoi = models.DateTimeField(null=True, blank=True)
    cree_par = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='newsletters')

    class Meta:
        verbose_name = "Newsletter"
        verbose_name_plural = "Newsletters"
        ordering = ['-date_creation']

    def __str__(self):
        return self.sujet


class EnvoiEmail(models.Model):
    """Enregistrement de chaque email envoyé"""
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('envoye', 'Envoyé'),
        ('echec', 'Échec'),
        ('rebondi', 'Rebondi'),
    ]

    newsletter = models.ForeignKey(Newsletter, on_delete=models.CASCADE, related_name='emails')
    campagne = models.ForeignKey(Campagne, on_delete=models.CASCADE, related_name='emails', null=True, blank=True)
    contact = models.ForeignKey(Contact, on_delete=models.CASCADE, related_name='emails_recus')
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    ouvert = models.BooleanField(default=False)
    date_ouverture = models.DateTimeField(null=True, blank=True)
    clique = models.BooleanField(default=False)
    date_clic = models.DateTimeField(null=True, blank=True)
    date_envoi = models.DateTimeField(auto_now_add=True)
    message_erreur = models.TextField(blank=True)

    class Meta:
        verbose_name = "Envoi Email"
        verbose_name_plural = "Envois Emails"
        ordering = ['-date_envoi']

    def __str__(self):
        return f"{self.newsletter.sujet} → {self.contact.email}"


class Lead(models.Model):
    """Lead généré via formulaire ou campagne"""
    STATUT_CHOICES = [
        ('nouveau', 'Nouveau'),
        ('contacte', 'Contacté'),
        ('qualifie', 'Qualifié'),
        ('non_qualifie', 'Non qualifié'),
        ('converti', 'Converti'),
    ]

    SOURCE_CHOICES = [
        ('formulaire_web', 'Formulaire Web'),
        ('campagne_email', 'Campagne Email'),
        ('reseaux_sociaux', 'Réseaux Sociaux'),
        ('evenement', 'Événement'),
        ('referral', 'Référence'),
        ('autre', 'Autre'),
    ]

    prenom = models.CharField(max_length=100)
    nom = models.CharField(max_length=100)
    email = models.EmailField()
    telephone = models.CharField(max_length=20, blank=True)
    entreprise = models.CharField(max_length=200, blank=True)
    poste = models.CharField(max_length=200, blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='nouveau')
    source = models.CharField(max_length=30, choices=SOURCE_CHOICES, default='formulaire_web')
    campagne = models.ForeignKey(Campagne, on_delete=models.SET_NULL, null=True, blank=True, related_name='leads')
    message = models.TextField(blank=True)
    score = models.IntegerField(default=0, help_text="Score de qualification (0-100)")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    assigne_a = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='leads_assignes')
    converti_en_contact = models.ForeignKey(Contact, on_delete=models.SET_NULL, null=True, blank=True, related_name='lead_source')
    notes = models.TextField(blank=True)

    class Meta:
        verbose_name = "Lead"
        verbose_name_plural = "Leads"
        ordering = ['-date_creation']

    def __str__(self):
        return f"{self.prenom} {self.nom} ({self.get_statut_display()})"

    def nom_complet(self):
        return f"{self.prenom} {self.nom}"


class FormulaireLead(models.Model):
    """Formulaire de capture de leads"""
    nom = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    campagne = models.ForeignKey(Campagne, on_delete=models.SET_NULL, null=True, blank=True, related_name='formulaires')
    actif = models.BooleanField(default=True)
    champs = models.JSONField(default=list, help_text="Liste des champs du formulaire")
    date_creation = models.DateTimeField(auto_now_add=True)
    cree_par = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='formulaires')
    nombre_soumissions = models.IntegerField(default=0)

    class Meta:
        verbose_name = "Formulaire Lead"
        verbose_name_plural = "Formulaires Lead"
        ordering = ['-date_creation']

    def __str__(self):
        return self.nom
    TYPE_CAMPAGNE = [
        ('newsletter', 'Newsletter'),
        ('promotion', 'Promotion'),
        ('relance', 'Relance'),
        ('bienvenue', 'Bienvenue'),
        ('autre', 'Autre'),
    ]
    
    STATUT_CHOICES = [
        ('brouillon', 'Brouillon'),
        ('planifiee', 'Planifiée'),
        ('active', 'Active'),
        ('terminee', 'Terminée'),
        ('annulee', 'Annulée'),
    ]
    
    nom = models.CharField(max_length=200)
    type_campagne = models.CharField(max_length=20, choices=TYPE_CAMPAGNE, default='newsletter')
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='brouillon')
    
    description = models.TextField(blank=True)
    
    # Planification
    date_envoi = models.DateTimeField(null=True, blank=True)
    date_fin = models.DateTimeField(null=True, blank=True)
    
    # Segmentation
    segment = models.CharField(max_length=100, blank=True, help_text="Type de clients ciblés")
    
    # Contenu
    sujet = models.CharField(max_length=200)
    contenu_html = models.TextField()
    contenu_texte = models.TextField(blank=True)
    
    # Statistiques
    emails_envoyes = models.IntegerField(default=0)
    emails_ouverts = models.IntegerField(default=0)
    clics = models.IntegerField(default=0)
    conversions = models.IntegerField(default=0)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Campagne"
        verbose_name_plural = "Campagnes"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.nom} ({self.get_statut_display()})"
    
    @property
    def taux_ouverture(self):
        """Calcule le taux d'ouverture"""
        if self.emails_envoyes == 0:
            return 0
        return (self.emails_ouverts / self.emails_envoyes) * 100
    
    @property
    def taux_clic(self):
        """Calcule le taux de clic"""
        if self.emails_envoyes == 0:
            return 0
        return (self.clics / self.emails_envoyes) * 100
    
    @property
    def taux_conversion(self):
        """Calcule le taux de conversion"""
        if self.emails_envoyes == 0:
            return 0
        return (self.conversions / self.emails_envoyes) * 100


class EmailEnvoye(models.Model):
    """Emails envoyés individuels"""
    TYPE_EMAIL = [
        ('transactionnel', 'Transactionnel'),
        ('marketing', 'Marketing'),
        ('notification', 'Notification'),
    ]
    
    STATUT_EMAIL = [
        ('envoye', 'Envoyé'),
        ('ouvert', 'Ouvert'),
        ('clique', 'Cliqué'),
        ('erreur', 'Erreur'),
    ]
    
    campagne = models.ForeignKey(Campagne, on_delete=models.SET_NULL, null=True, blank=True, related_name='emails')
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='emails_recus')
    
    type_email = models.CharField(max_length=20, choices=TYPE_EMAIL, default='marketing')
    statut = models.CharField(max_length=20, choices=STATUT_EMAIL, default='envoye')
    
    sujet = models.CharField(max_length=200)
    contenu = models.TextField()
    
    # Suivi
    date_envoi = models.DateTimeField(default=timezone.now)
    date_ouverture = models.DateTimeField(null=True, blank=True)
    date_clic = models.DateTimeField(null=True, blank=True)
    
    # Erreurs
    erreur = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Email envoyé"
        verbose_name_plural = "Emails envoyés"
        ordering = ['-date_envoi']
    
    def __str__(self):
        return f"{self.sujet} → {self.client.email}"


class SequenceEmail(models.Model):
    """Séquence d'emails automatisés"""
    TYPE_SEQUENCE = [
        ('bienvenue', 'Bienvenue'),
        ('panier_abandonne', 'Panier abandonné'),
        ('nurturing', 'Nurturing'),
        ('reactivation', 'Réactivation'),
    ]
    
    nom = models.CharField(max_length=200)
    type_sequence = models.CharField(max_length=30, choices=TYPE_SEQUENCE)
    description = models.TextField(blank=True)
    
    actif = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Séquence email"
        verbose_name_plural = "Séquences email"
    
    def __str__(self):
        return self.nom


class EmailSequence(models.Model):
    """Email individuel dans une séquence"""
    sequence = models.ForeignKey(SequenceEmail, on_delete=models.CASCADE, related_name='emails')
    
    ordre = models.IntegerField(default=1)
    delai_jours = models.IntegerField(default=0, help_text="Nombre de jours après le déclencheur")
    
    sujet = models.CharField(max_length=200)
    contenu_html = models.TextField()
    contenu_texte = models.TextField(blank=True)
    
    actif = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Email de séquence"
        verbose_name_plural = "Emails de séquence"
        ordering = ['sequence', 'ordre']
    
    def __str__(self):
        return f"{self.sequence.nom} - Jour {self.delai_jours}"
