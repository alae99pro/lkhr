from django.urls import path
from . import views

urlpatterns = [
    path("", views.marketing_dashboard, name="marketing_dashboard"),
    path("campagnes/", views.campagne_list, name="campagne_list"),
    path("campagnes/create/", views.campagne_create, name="campagne_create"),
    path("campagnes/<int:pk>/", views.campagne_detail, name="campagne_detail"),
    path("campagnes/<int:pk>/edit/", views.campagne_edit, name="campagne_edit"),
    path("campagnes/<int:pk>/delete/", views.campagne_delete, name="campagne_delete"),
    path("campagnes/<int:pk>/duplicate/", views.campagne_duplicate, name="campagne_duplicate"),
    path("campagnes/<int:pk>/send/", views.campagne_send, name="campagne_send"),
    path("emails/", views.email_list, name="email_list"),
    path("sequences/", views.sequence_list, name="sequence_list"),
    path("sequences/create/", views.sequence_create, name="sequence_create"),
    path("sequences/<int:pk>/", views.sequence_detail, name="sequence_detail"),
    path("sequences/<int:pk>/edit/", views.sequence_edit, name="sequence_edit"),
]
