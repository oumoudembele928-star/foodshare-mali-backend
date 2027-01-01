from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import Profil
from .models import Aliment
from .models import Reservation
from .models import Signalement

class ConnexionSerializer(TokenObtainPairSerializer):

    def validate(self, attrs):
        data = super().validate(attrs)

        utilisateur = self.user

        try:
            profil = utilisateur.profil
        except Profil.DoesNotExist:
            raise serializers.ValidationError(
                "Ce compte ne possède pas de profil."
            )

        data['utilisateur'] = {
            'id': utilisateur.id,
            'username': utilisateur.username,
            'email': utilisateur.email,
            'type_utilisateur': profil.type_utilisateur,
            'telephone': profil.telephone,
            'adresse': profil.adresse,
        }

        return data

class AlimentSerializer(serializers.ModelSerializer):
    commercant_id = serializers.IntegerField(read_only=True)
    nom_commercant = serializers.CharField(
        source='commercant.username',
        read_only=True
    )

    class Meta:
        model = Aliment

        fields = [
            'id',
            'nom',
            'description',
            'image',
            'quantite',
            'prix',
            'type_offre',
            'date_limite',
            'conditions_conservation',
            'lieu_recuperation',
            'allergenes',
            'nom_commercant',
            'commercant_id',
        ]

class ReservationCreationSerializer(serializers.Serializer):
    quantite = serializers.IntegerField(min_value=1)

class ReservationSerializer(serializers.ModelSerializer):

    aliment = AlimentSerializer(read_only=True)

    statut_affichage = serializers.CharField(
        source='get_statut_display',
        read_only=True
    )

    montant_total = serializers.SerializerMethodField()

    class Meta:
        model = Reservation

        fields = [
            'id',
            'aliment',
            'quantite',
            'statut',
            'statut_affichage',
            'date_reservation',
            'montant_total',
        ]

    def get_montant_total(self, obj):

        if obj.aliment.type_offre == 'don':
            return 0

        return obj.quantite * (obj.aliment.prix or 0)

class ProfilCommercantSerializer(serializers.ModelSerializer):

    responsable = serializers.CharField(
        source='utilisateur.username',
        read_only=True
    )

    telephone = serializers.SerializerMethodField()
    telephone_whatsapp = serializers.SerializerMethodField()

    class Meta:
        model = Profil

        fields = [
            'responsable',
            'nom_boutique',
            'adresse',
            'description_boutique',
            'photo_boutique',
            'telephone',
            'telephone_whatsapp',
            'autoriser_contact',
        ]

    def get_telephone(self, obj):
        if obj.autoriser_contact:
            return obj.telephone
        return None

    def get_telephone_whatsapp(self, obj):
        if obj.autoriser_contact:
            return obj.telephone_whatsapp
        return None

# ==========================================
# SIGNALEMENT D'UN ALIMENT
# ==========================================

class SignalementSerializer(serializers.ModelSerializer):

    class Meta:
        model = Signalement

        fields = [
            'motif',
            'description',
        ]