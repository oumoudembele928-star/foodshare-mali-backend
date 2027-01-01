from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import BasePermission, IsAuthenticated
from rest_framework.exceptions import ValidationError
from .models import Aliment, Profil, Reservation
from .serializers import AlimentSerializer, ReservationSerializer

class EstCommercant(BasePermission):
    def has_permission(self, request, view):
        return Profil.objects.filter(utilisateur=request.user, type_utilisateur='commercant').exists()

class PublicationSerializer(AlimentSerializer):
    quantite = serializers.IntegerField(min_value=0)
    est_expire = serializers.BooleanField(read_only=True)
    class Meta(AlimentSerializer.Meta):
        fields = AlimentSerializer.Meta.fields + ['disponible', 'masque_par_admin', 'est_expire']
        read_only_fields = ['masque_par_admin']

    def validate(self, attrs):
        def valeur(nom, defaut=None):
            return attrs.get(nom, getattr(self.instance, nom, defaut))
        if not self.instance and valeur('quantite', 0) < 1:
            raise ValidationError({'quantite': 'Quantité minimale : 1.'})
        if 'date_limite' in attrs and attrs['date_limite'] <= timezone.now():
            raise ValidationError({'date_limite': 'Choisissez une date future.'})
        offre, prix = valeur('type_offre', 'don'), valeur('prix', 0)
        if (offre == 'don' and prix != 0) or (offre == 'vente' and prix <= 0):
            raise ValidationError({'prix': 'Don : 0 FCFA. Vente : prix positif.'})
        return attrs

class BoutiqueSerializer(serializers.ModelSerializer):
    responsable = serializers.CharField(source='utilisateur.username', read_only=True)
    class Meta:
        model = Profil
        fields = ['responsable','nom_boutique','photo_boutique','telephone','telephone_whatsapp','adresse','description_boutique','autoriser_contact']

class DemandeSerializer(ReservationSerializer):
    nom_client = serializers.CharField(source='client.username', read_only=True)
    class Meta(ReservationSerializer.Meta):
        fields = ReservationSerializer.Meta.fields + ['nom_client']

class BaseCommercant(APIView):
    permission_classes = [IsAuthenticated, EstCommercant]
    def contexte(self):
        return {'request': self.request}

class TableauCommercant(BaseCommercant):
    def get(self, request):
        aliments = Aliment.objects.filter(commercant=request.user).order_by('-date_publication')
        demandes = Reservation.objects.filter(aliment__commercant=request.user).select_related('aliment','aliment__commercant','client').order_by('-date_reservation')
        return Response({'profil': BoutiqueSerializer(request.user.profil, context=self.contexte()).data,
            'aliments': PublicationSerializer(aliments, many=True, context=self.contexte()).data,
            'reservations': DemandeSerializer(demandes, many=True, context=self.contexte()).data})

class PublicationsCommercant(BaseCommercant):
    def post(self, request):
        s = PublicationSerializer(data=request.data, context=self.contexte())
        s.is_valid(raise_exception=True)
        s.save(commercant=request.user)
        return Response(s.data, status=201)

class PublicationCommercant(BaseCommercant):
    @transaction.atomic
    def patch(self, request, pk):
        a = get_object_or_404(Aliment.objects.select_for_update(), pk=pk, commercant=request.user)
        if a.masque_par_admin:
            raise ValidationError('Publication bloquée par l’administrateur.')
        s = PublicationSerializer(a, data=request.data, partial=True, context=self.contexte())
        s.is_valid(raise_exception=True)
        # Ne pas écraser le stock si une réservation est intervenue depuis l’ouverture du formulaire.
        if 'quantite' in s.validated_data:
            try:
                ancien = int(request.data.get('stock_initial'))
            except (ValueError, TypeError):
                raise ValidationError('Stock initial manquant.')
            if ancien != a.quantite:
                raise ValidationError('Le stock a changé. Actualisez la publication.')
        s.save()
        return Response(s.data)

    @transaction.atomic
    def delete(self, request, pk):
        a = get_object_or_404(Aliment.objects.select_for_update(), pk=pk, commercant=request.user)
        if a.masque_par_admin or a.reservations.exists() or a.signalements.exists():
            raise ValidationError('Suppression impossible : publication bloquée ou historique existant. Désactivez plutôt la publication si autorisé.')
        a.delete()
        return Response(status=204)

class ActionReservation(BaseCommercant):
    @transaction.atomic
    def post(self, request, pk, action):
        r = get_object_or_404(Reservation, pk=pk, aliment__commercant=request.user)
        transitions = {'confirmer': ('en_attente','confirmee'), 'refuser': ('en_attente','refusee'), 'recuperer': ('confirmee','recuperee'), 'annuler': ('confirmee','annulee')}
        if action not in transitions:
            raise ValidationError('Action inconnue.')
        avant, apres = transitions[action]
        if not Reservation.objects.filter(pk=r.pk, statut=avant).update(statut=apres):
            raise ValidationError('Cette réservation a déjà changé de statut.')
        if action in ('refuser','annuler'):
            Aliment.objects.filter(pk=r.aliment_id).update(quantite=F('quantite')+r.quantite)
        return Response({'statut': apres})

class MaBoutique(BaseCommercant):
    def patch(self, request):
        s = BoutiqueSerializer(request.user.profil, data=request.data, partial=True, context=self.contexte())
        s.is_valid(raise_exception=True)
        s.save()
        return Response(s.data)
