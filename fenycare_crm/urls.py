from django.urls import path
from . import views
from django.contrib import admin
from django.urls import path, include

app_name = 'sales'

urlpatterns = [
    # Pipeline
    path('', views.pipeline, name='pipeline'),

    # Prospects
    path('prospects/', views.prospect_list, name='prospect_list'),
    path('prospects/new/', views.prospect_create, name='prospect_create'),
    path('prospects/<uuid:pk>/edit/', views.prospect_edit, name='prospect_edit'),

    # Opportunités
    path('opportunites/', views.opportunite_list, name='opportunite_list'),
    path('opportunites/new/', views.opportunite_create, name='opportunite_create'),
    path('opportunites/<uuid:pk>/', views.opportunite_detail, name='opportunite_detail'),
    path('opportunites/<uuid:pk>/edit/', views.opportunite_edit, name='opportunite_edit'),
    path('opportunites/<uuid:pk>/delete/', views.opportunite_delete, name='opportunite_delete'),
    path('opportunites/<uuid:pk>/transition/', views.opportunite_transition, name='opportunite_transition'),

    # Devis
    path('devis/', views.devis_list, name='devis_list'),
    path('devis/new/', views.devis_create, name='devis_create'),
    path('devis/new/<uuid:opportunite_pk>/', views.devis_create, name='devis_create_pour_opp'),
    path('devis/<uuid:pk>/', views.devis_detail, name='devis_detail'),
    path('devis/<uuid:pk>/edit/', views.devis_edit, name='devis_edit'),
    path('devis/<uuid:pk>/statut/', views.devis_changer_statut, name='devis_changer_statut'),

    # Interactions
    path('interactions/new/', views.interaction_create, name='interaction_create'),
    path('interactions/new/<uuid:prospect_pk>/', views.interaction_create, name='interaction_create_prospect'),

    # HTMX / API
    path('htmx/card/<uuid:pk>/', views.htmx_kanban_card, name='htmx_kanban_card'),
    path('htmx/search-prospects/', views.htmx_search_prospects, name='htmx_search_prospects'),
    path('api/stats/', views.stats_pipeline_json, name='stats_pipeline_json'),
]