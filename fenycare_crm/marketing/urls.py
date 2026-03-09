from django.urls import path
from . import views

app_name = 'marketing'

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Campagnes
    path('campagnes/', views.campagne_list, name='campagne_list'),
    path('campagnes/nouvelle/', views.campagne_create, name='campagne_create'),
    path('campagnes/<int:pk>/', views.campagne_detail, name='campagne_detail'),
    path('campagnes/<int:pk>/modifier/', views.campagne_edit, name='campagne_edit'),
    path('campagnes/<int:pk>/supprimer/', views.campagne_delete, name='campagne_delete'),

    # Segments
    path('segments/', views.segment_list, name='segment_list'),
    path('segments/nouveau/', views.segment_create, name='segment_create'),
    path('segments/<int:pk>/', views.segment_detail, name='segment_detail'),
    path('segments/<int:pk>/modifier/', views.segment_edit, name='segment_edit'),
    path('segments/<int:pk>/supprimer/', views.segment_delete, name='segment_delete'),

    # Contacts
    path('contacts/', views.contact_list, name='contact_list'),
    path('contacts/nouveau/', views.contact_create, name='contact_create'),
    path('contacts/<int:pk>/', views.contact_detail, name='contact_detail'),
    path('contacts/<int:pk>/modifier/', views.contact_edit, name='contact_edit'),
    path('contacts/<int:pk>/supprimer/', views.contact_delete, name='contact_delete'),

    # Newsletters
    path('newsletters/', views.newsletter_list, name='newsletter_list'),
    path('newsletters/nouvelle/', views.newsletter_create, name='newsletter_create'),
    path('newsletters/<int:pk>/', views.newsletter_detail, name='newsletter_detail'),
    path('newsletters/<int:pk>/modifier/', views.newsletter_edit, name='newsletter_edit'),
    path('newsletters/<int:pk>/supprimer/', views.newsletter_delete, name='newsletter_delete'),

    # Leads
    path('leads/', views.lead_list, name='lead_list'),
    path('leads/nouveau/', views.lead_create, name='lead_create'),
    path('leads/<int:pk>/', views.lead_detail, name='lead_detail'),
    path('leads/<int:pk>/modifier/', views.lead_edit, name='lead_edit'),
    path('leads/<int:pk>/supprimer/', views.lead_delete, name='lead_delete'),
    path('leads/<int:pk>/convertir/', views.lead_convertir, name='lead_convertir'),

    # Formulaires
    path('formulaires/', views.formulaire_list, name='formulaire_list'),
    path('formulaires/nouveau/', views.formulaire_create, name='formulaire_create'),
    path('formulaires/<int:pk>/public/', views.formulaire_public, name='formulaire_public'),
"""
Marketing URLs
"""
from django.urls import path
from . import views

urlpatterns = [
    # Campagnes
    path('campagnes/', views.campagne_list, name='campagne_list'),
    path('campagnes/create/', views.campagne_create, name='campagne_create'),
    path('campagnes/<int:pk>/', views.campagne_detail, name='campagne_detail'),
    path('campagnes/<int:pk>/edit/', views.campagne_edit, name='campagne_edit'),
    
    # Emails
    path('emails/', views.email_list, name='email_list'),
    
    # Séquences
    path('sequences/', views.sequence_list, name='sequence_list'),
    path('sequences/<int:pk>/', views.sequence_detail, name='sequence_detail'),
]
