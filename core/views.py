from django.db.models import Count
from django.utils import timezone
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, get_object_or_404
from .forms import SignalementForm
from .models import Signalement
from django.contrib.auth import (
    authenticate, login, logout, get_user_model
)

from django.contrib.auth.decorators import (
    login_required, user_passes_test
)

from django.contrib import messages
from django.db import transaction
from django.db.models import F

from .forms import InscriptionForm, AlimentForm, ProfilCommercantForm
from .models import Profil, Aliment, Reservation

# PAGE D'ACCUEIL
def accueil(request):
    return render(request, 'core/accueil.html')


# INSCRIPTION
def inscription(request):
    if request.user.is_authenticated:
        return redirect('tableau_bord')

    if request.method == 'POST':
        form = InscriptionForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                user = form.save()

                Profil.objects.create(
                    utilisateur=user,
                    type_utilisateur=form.cleaned_data[
                        'type_utilisateur'
                    ],
                    telephone=form.cleaned_data['telephone']
                )

            login(request, user)

            messages.success(
                request,
                "Votre compte a été créé avec succès !"
            )

            return redirect('tableau_bord')
    else:
        form = InscriptionForm()

    return render(
        request,
        'core/inscription.html',
        {'form': form}
    )


# CONNEXION
def connexion(request):
    if request.user.is_authenticated:
        return redirect('tableau_bord')

    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('tableau_bord')

        messages.error(
            request,
            "Nom d'utilisateur ou mot de passe incorrect."
        )

    return render(request, 'core/connexion.html')

# TABLEAU DE BORD
@login_required
def tableau_bord(request):

    # Rediriger l'administrateur vers son espace
    if request.user.is_superuser:
        return redirect('espace_administrateur')

    profil = Profil.objects.filter(
        utilisateur=request.user
    ).first()

    aliments = Aliment.objects.none()
    reservations = Reservation.objects.none()
    reservations_recues = Reservation.objects.none()

    # Pagination client
    reservations_page = None
    statut_filtre = 'toutes'

    # Pagination commerçant
    reservations_recues_page = None
    statut_commercant = 'toutes'

    statistiques = {}

    # ====================================
    # ESPACE COMMERCANT
    # ====================================
    if profil and profil.type_utilisateur == 'commercant':

        # Aliments publiés
        aliments = Aliment.objects.filter(
            commercant=request.user
        ).order_by('-date_publication')

        # Toutes les réservations reçues
        reservations_recues = Reservation.objects.filter(
            aliment__commercant=request.user
        ).select_related(
            'aliment',
            'client'
        ).order_by('-date_reservation')

        # Statistiques calculées avant les filtres
        statistiques = {
            'total_aliments': aliments.count(),

            'reservations_attente': reservations_recues.filter(
                statut='en_attente'
            ).count(),

            'reservations_confirmees': reservations_recues.filter(
                statut='confirmee'
            ).count(),

            'reservations_recuperees': reservations_recues.filter(
                statut='recuperee'
            ).count(),
        }

        # Filtrer les réservations reçues
        statuts_autorises = [
            'en_attente',
            'confirmee',
            'recuperee',
            'annulee',
            'refusee',
        ]

        statut_commercant = request.GET.get(
            'statut', 'toutes'
        )

        if statut_commercant not in statuts_autorises:
            statut_commercant = 'toutes'

        if statut_commercant != 'toutes':
            reservations_recues = reservations_recues.filter(
                statut=statut_commercant
            )

        # Pagination commerçant
        paginator = Paginator(reservations_recues, 10)

        reservations_recues_page = paginator.get_page(
            request.GET.get('page')
        )

    # ====================================
    # ESPACE CLIENT
    # ====================================
    elif profil and profil.type_utilisateur == 'client':

        # Toutes les réservations du client
        reservations = Reservation.objects.filter(
            client=request.user
        ).select_related(
            'aliment',
            'aliment__commercant'
        ).order_by('-date_reservation')

        # Statistiques calculées avant les filtres
        statistiques = {
            'total_reservations': reservations.count(),

            'reservations_attente': reservations.filter(
                statut='en_attente'
            ).count(),

            'reservations_recuperees': reservations.filter(
                statut='recuperee'
            ).count(),
        }

        # Filtrer les réservations du client
        statuts_autorises = [
            'en_attente',
            'confirmee',
            'recuperee',
            'annulee',
            'refusee',
        ]

        statut_filtre = request.GET.get(
            'statut', 'toutes'
        )

        if statut_filtre not in statuts_autorises:
            statut_filtre = 'toutes'

        if statut_filtre != 'toutes':
            reservations = reservations.filter(
                statut=statut_filtre
            )

        # Pagination client
        paginator = Paginator(reservations, 10)

        reservations_page = paginator.get_page(
            request.GET.get('page')
        )

    # ====================================
    # CHOISIR LE TEMPLATE
    # ====================================
    if profil and profil.type_utilisateur == 'client':
        template = 'core/espace_client.html'

    elif profil and profil.type_utilisateur == 'commercant':
        template = 'core/espace_commercant.html'

    else:
        template = 'core/tableau_bord.html'

    # ====================================
    # ENVOYER LES DONNEES AUX TEMPLATES
    # ====================================
    return render(
        request,
        template,
        {
            'profil': profil,
            'aliments': aliments,

            # Réservations client
            'reservations': reservations,
            'reservations_page': reservations_page,
            'statut_filtre': statut_filtre,

            # Réservations commerçant
            'reservations_recues': reservations_recues,
            'reservations_recues_page': reservations_recues_page,
            'statut_commercant': statut_commercant,

            # Statistiques
            'statistiques': statistiques,
        }
    )

# AJOUTER UN ALIMENT
@login_required
def ajouter_aliment(request):

    profil = Profil.objects.filter(
        utilisateur=request.user
    ).first()

    # Seuls les commerçants peuvent publier
    if not profil or profil.type_utilisateur != 'commercant':
        messages.error(
            request,
            "Seuls les commerçants peuvent publier des aliments."
        )
        return redirect('tableau_bord')

    if request.method == 'POST':
        form = AlimentForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():
            aliment = form.save(commit=False)

            # Associer l'aliment au commerçant connecté
            aliment.commercant = request.user
            aliment.save()

            messages.success(
                request,
                "Votre aliment a été publié avec succès !"
            )

            return redirect('tableau_bord')

    else:
        form = AlimentForm()

    return render(
        request,
        'core/ajouter_aliment.html',
        {'form': form}
    )


# DECONNEXION
@login_required
def deconnexion(request):
    if request.method == 'POST':
        logout(request)
        return redirect('accueil')

    return redirect('tableau_bord')

# MODIFIER UNE PUBLICATION
@login_required
def modifier_aliment(request, aliment_id):

    aliment = get_object_or_404(
        Aliment,
        id=aliment_id,
        commercant=request.user
    )

    profil = Profil.objects.filter(
        utilisateur=request.user,
        type_utilisateur='commercant'
    ).first()

    if not profil:
        messages.error(
            request,
            "Accès réservé aux commerçants."
        )
        return redirect('tableau_bord')

    if request.method == 'POST':
        form = AlimentForm(
            request.POST,
            request.FILES,
            instance=aliment
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Publication modifiée avec succès !"
            )

            return redirect('tableau_bord')

    else:
        form = AlimentForm(instance=aliment)

    return render(
        request,
        'core/modifier_aliment.html',
        {
            'form': form,
            'aliment': aliment
        }
    )


# SUPPRIMER UNE PUBLICATION
@login_required
def supprimer_aliment(request, aliment_id):

    aliment = get_object_or_404(
        Aliment,
        id=aliment_id,
        commercant=request.user
    )

    if aliment.masque_par_admin:
        messages.error(
            request,
            "Cette publication est actuellement bloquée "
            "par l'administrateur et ne peut pas être supprimée."
        )
        return redirect('tableau_bord')

    if request.method == 'POST':

        aliment.delete()

        messages.success(
            request,
            "Publication supprimée avec succès !"
        )

        return redirect('tableau_bord')

    return render(
        request,
        'core/supprimer_aliment.html',
        {'aliment': aliment}
    )
# CONSULTER LES ALIMENTS DISPONIBLES
@login_required
def liste_aliments(request):

    profil = Profil.objects.filter(
        utilisateur=request.user
    ).first()

    if not profil or profil.type_utilisateur != 'client':
        messages.error(
            request,
            "Cette page est réservée aux clients."
        )
        return redirect('tableau_bord')

    aliments = Aliment.objects.filter(
        disponible=True,
        masque_par_admin=False,
        quantite__gt=0,
        date_limite__gt=timezone.now(),
        commercant__is_active=True
    ).order_by('-date_publication')

    return render(
        request,
        'core/liste_aliments.html',
        {'aliments': aliments}
    )


# RESERVER UN ALIMENT
@login_required
def reserver_aliment(request, aliment_id):

    profil = Profil.objects.filter(
        utilisateur=request.user,
        type_utilisateur='client'
    ).first()

    if not profil:
        messages.error(
            request,
            "Seuls les clients peuvent réserver des aliments."
        )
        return redirect('tableau_bord')

    aliment = get_object_or_404(
        Aliment,
        id=aliment_id
    )

    if request.method == 'POST':

        try:
            quantite = int(request.POST.get('quantite', '0'))
        except (ValueError, TypeError):
            quantite = 0

        if quantite < 1:
            messages.error(
                request,
                "Veuillez choisir une quantité valide."
            )
            return redirect(
                'reserver_aliment',
                aliment_id=aliment_id
            )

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
                messages.error(
                    request,
                    "Cet aliment est indisponible ou la quantité est insuffisante."
                )
                return redirect('liste_aliments')

            Reservation.objects.create(
                client=request.user,
                aliment=aliment,
                quantite=quantite,
                statut='en_attente'
            )

        messages.success(
            request,
            "Votre réservation a été enregistrée avec succès !"
        )

        return redirect('tableau_bord')

    if (
        not aliment.peut_etre_reserve
        or not aliment.commercant.is_active
    ):
        messages.error(
            request,
            "Cet aliment n'est plus disponible."
        )
        return redirect('liste_aliments')

    return render(
        request,
        'core/reserver_aliment.html',
        {'aliment': aliment}
    )
@login_required
def confirmer_reservation(request, reservation_id):
    reservation = get_object_or_404(
        Reservation,
        id=reservation_id,
        aliment__commercant=request.user
    )
    if request.method == 'POST':
        if reservation.statut == 'en_attente':
            reservation.statut = 'confirmee'
            reservation.save()

            messages.success(
                request,
                "Réservation confirmée avec succès !"
            )
        else:
            messages.error(
                request,
                "Cette réservation ne peut plus être confirmée."
            )

    return redirect('tableau_bord')


# REFUSER UNE RESERVATION
@login_required
def refuser_reservation(request, reservation_id):

    if request.method != 'POST':
        return redirect('tableau_bord')

    with transaction.atomic():

        reservation = get_object_or_404(
            Reservation.objects.select_for_update(),
            id=reservation_id,
            aliment__commercant=request.user
        )

        if reservation.statut == 'en_attente':

            # Remettre la quantité réservée en stock
            Aliment.objects.filter(
                id=reservation.aliment_id
            ).update(
                quantite=F('quantite') + reservation.quantite
            )

            # Modifier le statut
            reservation.statut = 'refusee'
            reservation.save(update_fields=['statut'])

            messages.success(
                request,
                "Réservation refusée. Quantité remise en stock."
            )

        else:
            messages.error(
                request,
                "Cette réservation ne peut plus être refusée."
            )

    return redirect('tableau_bord')

# MARQUER UNE RESERVATION COMME RECUPEREE
@login_required
def recuperer_reservation(request, reservation_id):

    if request.method != 'POST':
        return redirect('tableau_bord')

    with transaction.atomic():

        reservation = get_object_or_404(
            Reservation.objects.select_for_update(),
            id=reservation_id,
            aliment__commercant=request.user
        )

        if reservation.statut == 'confirmee':

            reservation.statut = 'recuperee'
            reservation.save(update_fields=['statut'])

            messages.success(
                request,
                "L'aliment a été marqué comme récupéré !"
            )

        else:
            messages.error(
                request,
                "Cette réservation ne peut pas être marquée comme récupérée."
            )

    return redirect('tableau_bord')
@login_required
def modifier_profil_commercant(request):

    profil = get_object_or_404(
        Profil,
        utilisateur=request.user,
        type_utilisateur='commercant'
    )

    if request.method == 'POST':
        form = ProfilCommercantForm(
            request.POST,
            request.FILES,
            instance=profil
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Votre profil commerçant a été mis à jour avec succès !"
            )

            return redirect('tableau_bord')

    else:
        form = ProfilCommercantForm(instance=profil)

    return render(
        request,
        'core/modifier_profil_commercant.html',
        {'form': form}
    )
@login_required
def profil_commercant(request, commercant_id):

    commercant = get_object_or_404(
        Profil.objects.select_related('utilisateur'),
        utilisateur_id=commercant_id,
        type_utilisateur='commercant'
    )

    # Récupérer les aliments disponibles de ce commerçant
    aliments = Aliment.objects.filter(
        commercant=commercant.utilisateur,
        disponible=True,
        masque_par_admin=False,
        quantite__gt=0,
        date_limite__gt=timezone.now()
    ).order_by('-date_publication')

    return render(
        request,
        'core/profil_commercant.html',
        {
            'commercant': commercant,
            'aliments': aliments
        }
    )
@login_required
def annuler_reservation(request, reservation_id):

    # Seul un formulaire POST peut annuler une réservation
    if request.method != 'POST':
        return redirect('tableau_bord')

    # Vérifier que l'utilisateur est un client
    profil = Profil.objects.filter(
        utilisateur=request.user,
        type_utilisateur='client'
    ).first()

    if not profil:
        messages.error(
            request,
            "Seuls les clients peuvent annuler leurs réservations."
        )
        return redirect('tableau_bord')

    with transaction.atomic():

        # Récupérer uniquement une réservation du client connecté
        reservation = get_object_or_404(
            Reservation.objects.select_for_update(),
            id=reservation_id,
            client=request.user
        )

        # Vérifier que la réservation est encore en attente
        if reservation.statut == 'en_attente':

            # Remettre la quantité réservée en stock
            Aliment.objects.filter(
                id=reservation.aliment_id
            ).update(
                quantite=F('quantite') + reservation.quantite
            )

            # Modifier le statut de la réservation
            reservation.statut = 'annulee'
            reservation.save(update_fields=['statut'])

            messages.success(
                request,
                "Votre réservation a été annulée. "
                "La quantité a été remise en stock."
            )

        else:
            messages.error(
                request,
                "Cette réservation ne peut plus être annulée."
            )

    return redirect('tableau_bord')

@login_required
@user_passes_test(lambda user: user.is_superuser)
def espace_administrateur(request):

    User = get_user_model()

    statistiques = {
        'utilisateurs': User.objects.count(),
        'commercants': Profil.objects.filter(
            type_utilisateur='commercant'
        ).count(),
        'clients': Profil.objects.filter(
            type_utilisateur='client'
        ).count(),
        'aliments': Aliment.objects.count(),
        'reservations': Reservation.objects.count(),
    }

    return render(
        request,
        'core/espace_administrateur.html',
        {'statistiques': statistiques}
    )
@login_required
@user_passes_test(lambda user: user.is_superuser)
def gestion_utilisateurs(request):
    User = get_user_model()

    utilisateurs = User.objects.select_related(
        'profil'
    ).order_by('-date_joined')

    return render(
        request,
        'core/gestion_utilisateurs.html',
        {'utilisateurs': utilisateurs}
    )


@login_required
@user_passes_test(lambda user: user.is_superuser)
def changer_statut_utilisateur(request, utilisateur_id):

    if request.method != 'POST':
        return redirect('gestion_utilisateurs')

    User = get_user_model()

    utilisateur = get_object_or_404(
        User,
        id=utilisateur_id
    )

    # Empêcher la désactivation de son propre compte
    if utilisateur.id == request.user.id:
        messages.error(
            request,
            "Vous ne pouvez pas désactiver votre propre compte."
        )
        return redirect('gestion_utilisateurs')

    # Protéger les autres superutilisateurs
    if utilisateur.is_superuser:
        messages.error(
            request,
            "Vous ne pouvez pas modifier le statut d'un superutilisateur."
        )
        return redirect('gestion_utilisateurs')

    utilisateur.is_active = not utilisateur.is_active
    utilisateur.save(update_fields=['is_active'])

    if utilisateur.is_active:
        messages.success(
            request,
            "Le compte a été réactivé avec succès."
        )
    else:
        messages.success(
            request,
            "Le compte a été désactivé avec succès."
        )

    return redirect('gestion_utilisateurs')
@login_required
@user_passes_test(lambda user: user.is_superuser)
def gestion_commercants(request):

    commercants = (
        Profil.objects
        .filter(type_utilisateur='commercant')
        .select_related('utilisateur')
        .annotate(
            nombre_aliments=Count('utilisateur__aliments')
        )
        .order_by('nom_boutique')
    )

    return render(
        request,
        'core/gestion_commercants.html',
        {'commercants': commercants}
    )
@login_required
@user_passes_test(lambda user: user.is_superuser)
def gestion_aliments(request):

    aliments = (
        Aliment.objects
        .select_related('commercant')
        .order_by('-date_publication')
    )

    return render(
        request,
        'core/gestion_aliments.html',
        {'aliments': aliments}
    )


@login_required
@user_passes_test(lambda user: user.is_superuser)
def changer_statut_aliment(request, aliment_id):

    if request.method != 'POST':
        return redirect('gestion_aliments')

    aliment = get_object_or_404(
        Aliment,
        id=aliment_id
    )

    aliment.masque_par_admin = not aliment.masque_par_admin

    aliment.save(update_fields=['masque_par_admin'])

    if aliment.masque_par_admin:
        messages.success(
            request,
            "La publication a été masquée par l'administrateur."
        )
    else:
        messages.success(
            request,
            "La publication a été réactivée par l'administrateur."
        )

    return redirect('gestion_aliments')
@login_required
def signaler_aliment(request, aliment_id):

    aliment = get_object_or_404(
        Aliment,
        id=aliment_id
    )

    if not hasattr(request.user, 'profil') or (
        request.user.profil.type_utilisateur != 'client'
    ):
        messages.error(
            request,
            "Seuls les clients peuvent signaler un aliment."
        )
        return redirect('liste_aliments')

    if request.method == 'POST':

        form = SignalementForm(request.POST)

        if form.is_valid():

            signalement = form.save(commit=False)
            signalement.client = request.user
            signalement.aliment = aliment
            signalement.save()

            messages.success(
                request,
                "Votre signalement a été envoyé à l'administrateur."
            )

            return redirect('liste_aliments')

    else:
        form = SignalementForm()

    return render(
        request,
        'core/signaler_aliment.html',
        {
            'form': form,
            'aliment': aliment
        }
    )
@login_required
@user_passes_test(lambda user: user.is_superuser)
def gestion_signalements(request):

    signalements = (
        Signalement.objects
        .select_related('client', 'aliment', 'aliment__commercant')
        .order_by('-date_signalement')
    )

    return render(
        request,
        'core/gestion_signalements.html',
        {'signalements': signalements}
    )


@login_required
@user_passes_test(lambda user: user.is_superuser)
def traiter_signalement(request, signalement_id):

    if request.method != 'POST':
        return redirect('gestion_signalements')

    signalement = get_object_or_404(
        Signalement,
        id=signalement_id
    )

    if signalement.statut != 'traite':
        signalement.statut = 'traite'
        signalement.save(update_fields=['statut'])

        messages.success(
            request,
            "Le signalement a été marqué comme traité."
        )

    return redirect('gestion_signalements')