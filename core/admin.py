# Register your models here.

from django.contrib import admin
from .models import Profil, Aliment, Reservation


@admin.register(Profil)
class ProfilAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'type_utilisateur', 'telephone')
    list_filter = ('type_utilisateur',)


@admin.register(Aliment)
class AlimentAdmin(admin.ModelAdmin):
    list_display = (
        'nom',
        'commercant',
        'quantite',
        'prix',
        'type_offre',
        'disponible'
    )
    list_filter = ('type_offre', 'disponible')
    search_fields = ('nom', 'description')


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = (
        'client',
        'aliment',
        'quantite',
        'statut',
        'date_reservation'
    )
    list_filter = ('statut',)
