from django.urls import path
from . import views

app_name = 'ventes'

urlpatterns = [
    # Pipeline
    path('',                                    views.pipeline,                name='pipeline'),

    # Opportunités
    path('opportunites/new/',                   views.opportunite_create,      name='opportunite_create'),
    path('opportunites/<int:pk>/',              views.opportunite_detail,      name='opportunite_detail'),
    path('opportunites/<int:pk>/edit/',         views.opportunite_edit,        name='opportunite_edit'),
    path('opportunites/<int:pk>/delete/',       views.opportunite_delete,      name='opportunite_delete'),
    path('opportunites/<int:pk>/transition/',   views.opportunite_transition,  name='opportunite_transition'),

    # Interactions
    path('opportunites/<int:opp_pk>/interactions/add/',  views.interaction_add,    name='interaction_add'),
    path('interactions/<int:pk>/delete/',                views.interaction_delete, name='interaction_delete'),

    # Devis
    path('opportunites/<int:opp_pk>/devis/new/', views.devis_create,  name='devis_create'),
    path('devis/<int:pk>/',                      views.devis_detail,  name='devis_detail'),
    path('devis/<int:pk>/edit/',                 views.devis_edit,    name='devis_edit'),
    path('devis/<int:pk>/delete/',               views.devis_delete,  name='devis_delete'),
]