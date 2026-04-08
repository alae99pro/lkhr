# Module Marketing - FenyCare CRM

## Structure des fichiers créés

```
fenycare_crm/marketing/
├── __init__.py
├── apps.py
├── admin.py
├── forms.py
├── models.py
├── urls.py
├── views.py
├── migrations/
│   └── __init__.py
└── templates/marketing/
    ├── dashboard.html
    ├── campagne_list.html
    ├── campagne_detail.html
    ├── campagne_form.html
    ├── campagne_confirm_delete.html
    ├── contact_list.html
    ├── contact_detail.html
    ├── contact_form.html
    ├── contact_confirm_delete.html
    ├── segment_list.html
    ├── segment_detail.html
    ├── segment_form.html
    ├── segment_confirm_delete.html
    ├── newsletter_list.html
    ├── newsletter_detail.html
    ├── newsletter_form.html
    ├── newsletter_confirm_delete.html
    ├── lead_list.html
    ├── lead_detail.html
    ├── lead_form.html
    ├── lead_confirm_delete.html
    ├── lead_convertir.html
    ├── formulaire_list.html
    ├── formulaire_form.html
    └── formulaire_public.html
```

---

## Installation en 3 étapes

### Étape 1 — Ajouter l'app dans settings.py

```python
INSTALLED_APPS = [
    ...
    'fenycare_crm.sales',     # déjà existant
    'fenycare_crm.marketing', # ← AJOUTER CECI
]
```

### Étape 2 — Ajouter les URLs dans le urls.py principal

```python
# fenycare_crm/urls.py (ou backend/urls.py selon votre config)
from django.urls import path, include

urlpatterns = [
    ...
    path('sales/', include('fenycare_crm.sales.urls')),       # déjà existant
    path('marketing/', include('fenycare_crm.marketing.urls')), # ← AJOUTER CECI
]
```

### Étape 3 — Migrer la base de données

```bash
python manage.py makemigrations marketing
python manage.py migrate
```

---

## Fonctionnalités du module

### 📣 Campagnes
- Création et gestion de campagnes (email, SMS, réseaux sociaux, display)
- Statuts : Brouillon → Planifiée → En cours → Terminée
- KPIs : taux d'ouverture, taux de clic, nombre de destinataires
- Association à des segments et newsletters

### 👥 Contacts
- Base de données contacts marketing
- Segmentation multi-segments
- Historique des emails reçus
- Statuts : Actif, Inactif, Désabonné, Bloqué

### 🏷️ Segments
- Groupes de contacts pour cibler les campagnes
- Critères de segmentation JSON
- Vue des contacts par segment

### 📧 Newsletters
- Création d'emails HTML avec variables ({{prenom}}, {{nom}})
- Suivi des ouvertures et clics
- Association aux campagnes

### 🎯 Leads
- Capture et qualification des leads
- Score de qualification (0-100)
- Pipeline : Nouveau → Contacté → Qualifié → Converti
- Conversion automatique en contact

### 📋 Formulaires
- Formulaires publics de capture (page standalone sans authentification)
- Lien partageable
- Compteur de soumissions
- Attribution automatique à une campagne

---

## Lien menu navigation (optionnel)

Ajouter dans votre template de navigation :

```html
<a href="{% url 'marketing:dashboard' %}" class="nav-link">
    <i class="fas fa-bullhorn me-2"></i>Marketing
</a>
```
