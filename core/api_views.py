from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import ConnexionSerializer
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny
from django.shortcuts import get_object_or_404
from .serializers import ProfilCommercantSerializer
from rest_framework.permissions import AllowAny
from .serializers import AlimentSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.db import transaction
from django.db.models import F
from .serializers import ReservationSerializer
from rest_framework.exceptions import PermissionDenied
from django.utils import timezone
from .models import Aliment, Profil, Reservation, Signalement
from .serializers import ReservationCreationSerializer
from .serializers import SignalementSerializer

class ConnexionAPIView(TokenObtainPairView):
    serializer_class = ConnexionSerializer
    permission_classes = [AllowAny]
class AlimentsDisponiblesAPIView(ListAPIView):

    serializer_class = AlimentSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Aliment.objects.filter(
            disponible=True,
            masque_par_admin=False,
            quantite__gt=0,
            date_limite__gt=timezone.now(),
            commercant__is_active=True
        ).order_by('-date_publication')

class ReserverAlimentAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request, aliment_id):

        # Vérifier que l'utilisateur est un client
        if not Profil.objects.filter(
            utilisateur=request.user,
            type_utilisateur='client'
        ).exists():

            return Response(
                {
                    'message': 'Seuls les clients peuvent réserver.'
                },
                status=status.HTTP_403_FORBIDDEN
            )

        # Vérifier la quantité envoyée
        serializer = ReservationCreationSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        quantite = serializer.validated_data['quantite']

        # Vérifier et diminuer le stock
        with transaction.atomic():

            updated = Aliment.objects.filter(
                id=aliment_id,
                disponible=True,
                masque_par_admin=False,
                commercant__is_active=True,
                quantite__gte=quantite,
                date_limite__gt=timezone.now()
            ).update(
                quantite=F('quantite') - quantite
            )

            if updated == 0:
                return Response(
                    {
                        'message': (
                            'Cet aliment est indisponible '
                            'ou la quantité est insuffisante.'
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Créer la réservation
            reservation = Reservation.objects.create(
                client=request.user,
                aliment_id=aliment_id,
                quantite=quantite,
                statut='en_attente'
            )

            aliment = Aliment.objects.get(id=aliment_id)

        return Response(
            {
                'message': 'Réservation enregistrée avec succès !',
                'reservation_id': reservation.id,
                'quantite_reservee': quantite,
                'quantite_disponible': aliment.quantite,
                'statut': reservation.statut
            },
            status=status.HTTP_201_CREATED
        )

class MesReservationsAPIView(ListAPIView):

    serializer_class = ReservationSerializer

    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        if not Profil.objects.filter(
            utilisateur=self.request.user,
            type_utilisateur='client'
        ).exists():

            raise PermissionDenied(
                "Cette page est réservée aux clients."
            )

        return Reservation.objects.filter(
            client=self.request.user
        ).select_related(
            'aliment',
            'aliment__commercant'
        ).order_by('-date_reservation')

class AnnulerReservationAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request, reservation_id):

        if not Profil.objects.filter(
            utilisateur=request.user,
            type_utilisateur='client'
        ).exists():
            return Response(
                {'message': 'Accès réservé aux clients.'},
                status=status.HTTP_403_FORBIDDEN
            )

        with transaction.atomic():

            reservation = Reservation.objects.filter(
                id=reservation_id,
                client=request.user
            ).first()

            if reservation is None:
                return Response(
                    {'message': 'Réservation introuvable.'},
                    status=status.HTTP_404_NOT_FOUND
                )

            updated = Reservation.objects.filter(
                id=reservation_id,
                client=request.user,
                statut='en_attente'
            ).update(statut='annulee')

            if updated == 0:
                return Response(
                    {
                        'message': 'Cette réservation ne peut plus être annulée.'
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Remettre la quantité en stock
            Aliment.objects.filter(
                id=reservation.aliment_id
            ).update(
                quantite=F('quantite') + reservation.quantite
            )

        return Response(
            {
                'message': 'Réservation annulée avec succès.',
                'statut': 'annulee'
            },
            status=status.HTTP_200_OK
        )

class ProfilCommercantAPIView(APIView):

    permission_classes = [AllowAny]

    def get(self, request, commercant_id):

        profil = get_object_or_404(
            Profil,
            utilisateur_id=commercant_id,
            type_utilisateur='commercant',
            utilisateur__is_active=True
        )

        aliments = Aliment.objects.filter(
            commercant_id=commercant_id,
            disponible=True,
            masque_par_admin=False,
            quantite__gt=0,
            date_limite__gt=timezone.now()
        ).order_by('-date_publication')

        profil_serializer = ProfilCommercantSerializer(
            profil,
            context={'request': request}
        )

        aliments_serializer = AlimentSerializer(
            aliments,
            many=True,
            context={'request': request}
        )

        return Response({
            'profil': profil_serializer.data,
            'aliments': aliments_serializer.data
        })

from .forms import InscriptionForm


class InscriptionAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        form = InscriptionForm(request.data)

        if not form.is_valid():
            return Response(
                {
                    'message': 'Veuillez vérifier les informations.',
                    'erreurs': form.errors.get_json_data()
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():
            utilisateur = form.save()

            Profil.objects.update_or_create(
                utilisateur=utilisateur,
                defaults={
                    'type_utilisateur': form.cleaned_data['type_utilisateur'],
                    'telephone': form.cleaned_data.get('telephone', '')
                }
            )

        return Response(
            {
                'message': 'Compte créé avec succès !'
            },
            status=status.HTTP_201_CREATED
        )

# ==========================================
# SIGNALEMENT D'UN ALIMENT
# ==========================================

class SignalerAlimentAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request, aliment_id):

        # Vérifier que l'utilisateur est un client
        if not Profil.objects.filter(
            utilisateur=request.user,
            type_utilisateur='client'
        ).exists():

            return Response(
                {
                    'message': 'Seuls les clients peuvent signaler un aliment.'
                },
                status=status.HTTP_403_FORBIDDEN
            )

        # Vérifier que l'aliment existe
        aliment = get_object_or_404(
            Aliment,
            id=aliment_id
        )

        # Vérifier les informations du signalement
        serializer = SignalementSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        # Enregistrer le signalement
        signalement = serializer.save(
            client=request.user,
            aliment=aliment,
            statut='en_attente'
        )

        return Response(
            {
                'message': 'Votre signalement a été envoyé avec succès.',
                'signalement_id': signalement.id,
                'statut': signalement.statut
            },
            status=status.HTTP_201_CREATED
        )