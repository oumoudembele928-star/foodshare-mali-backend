
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.utils import timezone


class Profil(models.Model):
    TYPES = [
        ('client', 'Client'),
        ('commercant', 'Commerçant'),
    ]

    utilisateur = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profil'
    )

    type_utilisateur = models.CharField(
        max_length=20,
        choices=TYPES,
        default='client'
    )

    telephone = models.CharField(max_length=20, blank=True)
    adresse = models.CharField(max_length=200, blank=True)

    # Informations du commerçant
    nom_boutique = models.CharField(
        max_length=150,
        blank=True
    )

    telephone_whatsapp = models.CharField(
        max_length=20,
        blank=True
    )

    description_boutique = models.TextField(
        blank=True
    )
    photo_boutique = models.ImageField(
        upload_to='boutiques/',
        blank=True,
        null=True
    )
    autoriser_contact = models.BooleanField(
        default=False,
        verbose_name="J'autorise l'affichage de mes coordonnées professionnelles"
    )

    def __str__(self):
        return self.utilisateur.username


class Aliment(models.Model):
    TYPES_OFFRE = [
        ('don', 'Don gratuit'),
        ('vente', 'Vente à prix réduit'),
    ]

    nom = models.CharField(max_length=150)
    description = models.TextField()
    image = models.ImageField(
        upload_to='aliments/',
        blank=True,
        null=True
    )
    quantite = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )
    prix = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)]
    )
    type_offre = models.CharField(
        max_length=10,
        choices=TYPES_OFFRE,
        default='don'
    )
    commercant = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='aliments'
    )
    date_publication = models.DateTimeField(auto_now_add=True)
    date_limite = models.DateTimeField()
    conditions_conservation = models.TextField()
    lieu_recuperation = models.CharField(
        max_length=255,
        blank=True
    )
    allergenes = models.CharField(
        max_length=255,
        blank=True
    )
    disponible = models.BooleanField(default=True)
    # Permet à l'administrateur de masquer une publication
    masque_par_admin = models.BooleanField(default=False)
    # Vérifier si la date limite est dépassée
    @property
    def est_expire(self):
        return timezone.now() >= self.date_limite

    # Vérifier si l'aliment peut être réservé
    @property
    def peut_etre_reserve(self):
        return (
            self.disponible
            and not self.est_expire
            and self.quantite > 0
        )

    def __str__(self):
        return self.nom



class Reservation(models.Model):
    STATUTS = [
        ('en_attente', 'En attente'),
        ('confirmee', 'Confirmée'),
        ('recuperee', 'Récupérée'),
        ('annulee', 'Annulée'),
        ('annulee', 'Annulée par le client'),
        ('refusee', 'Refusée par le commerçant'),
    ]

    client = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reservations'
    )
    aliment = models.ForeignKey(
        Aliment,
        on_delete=models.CASCADE,
        related_name='reservations'
    )
    quantite = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )
    statut = models.CharField(
        max_length=20,
        choices=STATUTS,
        default='en_attente'
    )
    date_reservation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.client.username} - {self.aliment.nom}"
class Signalement(models.Model):

    MOTIFS = [
        ('aliment_abime', 'Aliment abîmé ou suspect'),
        ('description', 'Description trompeuse'),
        ('prix', 'Problème de prix'),
        ('comportement', 'Comportement du commerçant'),
        ('autre', 'Autre problème'),
    ]

    STATUTS = [
        ('en_attente', 'En attente'),
        ('traite', 'Traité'),
    ]

    client = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='signalements'
    )

    aliment = models.ForeignKey(
        Aliment,
        on_delete=models.CASCADE,
        related_name='signalements'
    )

    motif = models.CharField(
        max_length=30,
        choices=MOTIFS
    )

    description = models.TextField(
        blank=True
    )

    statut = models.CharField(
        max_length=20,
        choices=STATUTS,
        default='en_attente'
    )

    date_signalement = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.client.username} - {self.aliment.nom}"