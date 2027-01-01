from django.urls import path
from .api_views import SignalerAlimentAPIView
from rest_framework_simplejwt.views import TokenRefreshView
from .api_views import (ConnexionAPIView, AlimentsDisponiblesAPIView, ReserverAlimentAPIView, MesReservationsAPIView, AnnulerReservationAPIView, ProfilCommercantAPIView)
from .api_commercant import TableauCommercant, PublicationsCommercant, PublicationCommercant, ActionReservation, MaBoutique
from .api_views import InscriptionAPIView
urlpatterns = [
    path('connexion/', ConnexionAPIView.as_view(), name='api_connexion'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('aliments/', AlimentsDisponiblesAPIView.as_view(), name='api_aliments'),
    path('aliments/<int:aliment_id>/reserver/', ReserverAlimentAPIView.as_view(), name='api_reserver_aliment'),
    path('mes-reservations/', MesReservationsAPIView.as_view(), name='api_mes_reservations'),
    path('reservations/<int:reservation_id>/annuler/', AnnulerReservationAPIView.as_view(), name='api_annuler_reservation'),
    path('profil-commercant/<int:commercant_id>/', ProfilCommercantAPIView.as_view(), name='api_profil_commercant'),
    path('commercant/tableau/', TableauCommercant.as_view()),
    path('commercant/publications/', PublicationsCommercant.as_view()),
    path('commercant/publications/<int:pk>/', PublicationCommercant.as_view()),
    path('commercant/reservations/<int:pk>/<str:action>/', ActionReservation.as_view()),
    path('commercant/boutique/', MaBoutique.as_view()),
path(
    'inscription/',
    InscriptionAPIView.as_view(),
    name='api_inscription'
),
# Signalement d'un aliment
path(
    'aliments/<int:aliment_id>/signaler/',
    SignalerAlimentAPIView.as_view(),
    name='api_signaler_aliment'
),
]
