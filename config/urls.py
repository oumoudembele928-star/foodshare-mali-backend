
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from core import views

urlpatterns = [

    # PAGE D'ACCUEIL
    path(
        '',
        views.accueil,
        name='accueil'
    ),

    # INSCRIPTION
    path(
        'inscription/',
        views.inscription,
        name='inscription'
    ),

    # CONNEXION
    path(
        'connexion/',
        views.connexion,
        name='connexion'
    ),

    # TABLEAU DE BORD
    path(
        'tableau-bord/',
        views.tableau_bord,
        name='tableau_bord'
    ),

    # PUBLIER UN ALIMENT
    path(
        'ajouter-aliment/',
        views.ajouter_aliment,
        name='ajouter_aliment'
    ),

    # MODIFIER UN ALIMENT
    path(
        'modifier-aliment/<int:aliment_id>/',
        views.modifier_aliment,
        name='modifier_aliment'
    ),

    # SUPPRIMER UN ALIMENT
    path(
        'supprimer-aliment/<int:aliment_id>/',
        views.supprimer_aliment,
        name='supprimer_aliment'
    ),

    # DECONNEXION
    path(
        'deconnexion/',
        views.deconnexion,
        name='deconnexion'
    ),

    # ADMINISTRATION DJANGO
    path(
        'admin/',
        admin.site.urls
    ),

# LISTE DES ALIMENTS POUR LES CLIENTS
path(
    'liste-aliments/',
    views.liste_aliments,
    name='liste_aliments'
),
# RESERVER UN ALIMENT
path(
    'reserver-aliment/<int:aliment_id>/',
    views.reserver_aliment,
    name='reserver_aliment'
),
path(
    'confirmer-reservation/<int:reservation_id>/',
    views.confirmer_reservation,
    name='confirmer_reservation'
),
path(
    'refuser-reservation/<int:reservation_id>/',
    views.refuser_reservation,
    name='refuser_reservation'
),
path(
    'recuperer-reservation/<int:reservation_id>/',
    views.recuperer_reservation,
    name='recuperer_reservation'
),
path(
    'modifier-profil-commercant/',
    views.modifier_profil_commercant,
    name='modifier_profil_commercant'
),
path(
    'profil-commercant/<int:commercant_id>/',
    views.profil_commercant,
    name='profil_commercant'
),
path(
    'annuler-reservation/<int:reservation_id>/',
    views.annuler_reservation,
    name='annuler_reservation'
),
path(
    'administration/',
    views.espace_administrateur,
    name='espace_administrateur'
),
path(
    'administration/utilisateurs/',
    views.gestion_utilisateurs,
    name='gestion_utilisateurs'
),

path(
    'administration/utilisateurs/<int:utilisateur_id>/statut/',
    views.changer_statut_utilisateur,
    name='changer_statut_utilisateur'
),
path(
    'administration/commercants/',
    views.gestion_commercants,
    name='gestion_commercants'
),
path(
    'administration/aliments/',
    views.gestion_aliments,
    name='gestion_aliments'
),

path(
    'administration/aliments/<int:aliment_id>/statut/',
    views.changer_statut_aliment,
    name='changer_statut_aliment'
),
path(
    'aliment/<int:aliment_id>/signaler/',
    views.signaler_aliment,
    name='signaler_aliment'
),
path(
    'administration/signalements/',
    views.gestion_signalements,
    name='gestion_signalements'
),

path(
    'administration/signalements/<int:signalement_id>/traiter/',
    views.traiter_signalement,
    name='traiter_signalement'
),
path('api/', include('core.api_urls')),
]

# AFFICHAGE DES IMAGES EN LOCAL
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
