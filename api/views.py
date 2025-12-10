from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from rest_framework import viewsets, permissions
from .models import User, Agency, PrestationType, AppelOffres
from .serializers import UserSerializer, AgencySerializer, PrestationTypeSerializer, AppelOffresSerializer  # Ajout des manquants
from django.views.decorators.csrf import csrf_exempt
from datetime import date, datetime 
from django.db.models import Count
from django.http import JsonResponse
from rest_framework.views import APIView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken


def connexion_view(request):
    """Render login page and authenticate by email + password."""
    context = {}

    # if already authenticated, go to dashboard
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = None
        if email:
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                user = None

        if user and user.check_password(password):
            if user.is_active:
                auth_login(request, user)
                return redirect('dashboard')
            else:
                context['error'] = 'Compte en attente de validation par l\'administrateur.'
        else:
            context['error'] = 'Email ou mot de passe incorrect.'

    return render(request, 'api/connexion.html', context)


def inscription_view(request):
    """Render registration page and create user (inactive by default).
    Admin must validate the account in Django admin before it becomes usable.
    """
    context = {}
    if request.method == 'POST':
        username = request.POST.get('username')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        poste = request.POST.get('poste')
        agence_id = request.POST.get('agence')
        password = request.POST.get('password')  # optional; if empty default will be used

        # basic validation
        errors = []
        if not username:
            errors.append('Le pseudo est requis.')
        if not first_name:
            errors.append('Le prénom est requis.')
        if not email:
            errors.append('L\'email est requis.')

        if User.objects.filter(username=username).exists():
            errors.append('Ce pseudo est déjà utilisé.')
        if User.objects.filter(email=email).exists():
            errors.append('Cet email est déjà utilisé.')

        agence = None
        if agence_id:
            try:
                agence = Agency.objects.get(pk=agence_id)
            except Agency.DoesNotExist:
                agence = None

        if not errors:
            user = User(
                username=username,
                first_name=first_name,
                last_name=last_name or '',
                email=email,
                poste=poste or User.Poste.COMMERCIAL,
            )
            if agence:
                user.agence = agence
            # password handling and inactive flag are handled by serializer/create normally,
            # but here we mirror that behavior
            DEFAULT_PASSWORD = 'groupeparera*25'
            if password:
                user.set_password(password)
            else:
                user.set_password(DEFAULT_PASSWORD)
            # handle uploaded photo
            photo = None
            if request.FILES:
                photo = request.FILES.get('photo')
            if photo:
                user.photo = photo
            user.is_active = False
            user.save()
            context['success'] = 'Inscription réussie. Le compte doit être validé par un administrateur.'
        else:
            context['errors'] = errors

    context['agencies'] = Agency.objects.all()
    return render(request, 'api/inscription.html', context)


@login_required
def dashboard_view(request):
    """Render role-specific dashboard template based on user's poste."""
    user = request.user
    poste = user.poste
    # map poste values to templates
    template_map = {
        'COMM': 'poste/base_commercial.html',
        'CA': 'poste/base_ca.html',
        'PROD': 'poste/base_prod.html',
    }
    template_name = template_map.get(poste, 'poste/base.html')
    # provide agencies via context (also available via context processor)
    context = {
        'user': user,
        'agencies': Agency.objects.all(),
    }
    return render(request, template_name, context)


def logout_view(request):
    """Logout user and redirect to connexion page."""
    auth_logout(request)
    return redirect('connexion')


@login_required
def switch_view(request):
    """Display all users filterable by agency and poste."""
    users = User.objects.filter(is_active=True)
    agencies = Agency.objects.all()
    poste_choices = User.Poste.choices

    # filter by agency
    agency_id = request.GET.get('agency')
    if agency_id:
        users = users.filter(agence_id=agency_id)

    # filter by poste
    poste = request.GET.get('poste')
    if poste:
        users = users.filter(poste=poste)

    context = {
        'users': users,
        'agencies': agencies,
        'poste_choices': poste_choices,
        'selected_agency': agency_id,
        'selected_poste': poste,
    }
    return render(request, 'poste/switch.html', context)


@login_required
def agencies_view(request):
    """Display all agencies with member count breakdown by poste."""
    agencies = Agency.objects.all()
    poste_choices = User.Poste.choices

    # enrich agencies with poste breakdown
    agencies_data = []
    for agency in agencies:
        poste_breakdown = {}
        for poste_value, poste_label in poste_choices:
            count = agency.members.filter(poste=poste_value).count()
            poste_breakdown[poste_label] = count
        agencies_data.append({
            'agency': agency,
            'poste_breakdown': poste_breakdown,
            'total_members': agency.member_count(),
        })

    context = {
        'agencies_data': agencies_data,
        'poste_choices': poste_choices,
    }
    return render(request, 'poste/agencies.html', context)


@login_required
def profil_view(request):
    """Display the logged-in user's profile."""
    user = request.user
    context = {'user': user}
    return render(request, 'api/profile.html', context)


@login_required
def modifier_profil_view(request):
    """Allow user to modify their profile except 'poste' and 'agence'."""
    user = request.user
    context = {'user': user}
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        prestation_ids = request.POST.getlist('prestation_types')

        errors = []
        if not first_name:
            errors.append('Le prénom est requis.')
        if not email:
            errors.append('L\'email est requis.')
        if User.objects.exclude(pk=user.pk).filter(email=email).exists():
            errors.append('Cet email est déjà utilisé.')

        if not errors:
            user.first_name = first_name
            user.last_name = last_name or ''
            user.email = email
            if password:
                user.set_password(password)
            # handle photo
            if request.FILES:
                photo = request.FILES.get('photo')
                if photo:
                    user.photo = photo
            # update prestation types
            if prestation_ids:
                prestations = PrestationType.objects.filter(pk__in=prestation_ids)
                user.prestation_types.set(prestations)
            else:
                user.prestation_types.clear()

            user.save()
            context['success'] = "Profil mis à jour."
        else:
            context['errors'] = errors

    context['prestations'] = PrestationType.objects.all().order_by('name')
    return render(request, 'api/modifier_profil.html', context)


# ViewSets avec permissions sécurisées (changement clé)

class LoginAPIView(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        if not email or not password:
            return Response({'error': 'Email et mot de passe requis.'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Trouve l'utilisateur par email
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({'error': 'Identifiants invalides.'}, status=status.HTTP_401_UNAUTHORIZED)
        
        # Authentifie (adapte authenticate si besoin pour email)
        user = authenticate(request, username=user.username, password=password)  # Utilise username interne
        if user and user.is_active:
            refresh = RefreshToken.for_user(user)
            return Response({
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user': {'id': user.id, 'email': user.email, 'poste': user.poste}  # Infos basiques
            })
        return Response({'error': 'Identifiants invalides ou compte inactif.'}, status=status.HTTP_401_UNAUTHORIZED)
    

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]  # Fix: Pas AllowAny !

    def get_queryset(self):
        # Sécurité: Seulement voir ses propres users ou admin
        if self.request.user.is_staff:
            return User.objects.all()
        return User.objects.filter(id=self.request.user.id)


class AgencyViewSet(viewsets.ModelViewSet):
    queryset = Agency.objects.all()
    serializer_class = AgencySerializer
    permission_classes = [permissions.IsAuthenticated]  # Fix


class PrestationTypeViewSet(viewsets.ModelViewSet):  # Ajout
    queryset = PrestationType.objects.all()
    serializer_class = PrestationTypeSerializer
    permission_classes = [permissions.IsAuthenticated]


class AppelOffresViewSet(viewsets.ModelViewSet):  # Ajout
    queryset = AppelOffres.objects.all()
    serializer_class = AppelOffresSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Sécurité: Seulement AO du user ou de son agence
        if self.request.user.is_staff:
            return AppelOffres.objects.all()
        return AppelOffres.objects.filter(responsable_com=self.request.user)  # Nouveau nom


# Crée une appel d'offre pour le poste 'COMMERCIAL' (Fix noms champs + statuts)
@login_required
def create_appel_offre(request):
    if request.user.poste != User.Poste.COMMERCIAL:  # Sécurité ajoutée
        messages.error(request, "Accès refusé.")
        return redirect('dashboard')

    if request.method == 'POST':
        # Parser les dates (ex. format 'YYYY-MM-DDTHH:MM' depuis <input type="datetime-local">)
        def parse_date(date_str):
            return datetime.strptime(date_str, '%Y-%m-%dT%H:%M') if date_str else None

        date_debut_prevue_ao = parse_date(request.POST.get('date_debut_prevue_ao'))  # Fix nom
        date_debut_reelle_ao = parse_date(request.POST.get('date_debut_reelle_ao'))
        date_fin_prevue_ao = parse_date(request.POST.get('date_fin_prevue_ao'))
        date_fin_reelle_ao = parse_date(request.POST.get('date_fin_reelle_ao'))
        description_ao = request.POST.get('description_ao')  # Fix
        prestation_ids = request.POST.getlist('prestations')
        
        next_number = AppelOffres.objects.filter(reference_id__startswith=f"AO-{date.today().year}").aggregate(total=Count('id'))['total'] + 1  # Fix
        reference_id = f"AO-{date.today().year}-{str(next_number).zfill(3)}"

        responsable_ca = User.objects.filter(poste=User.Poste.CA).first()
        if not responsable_ca:
            messages.warning(request, "Aucun responsable CA trouvé ; assigné à vous-même.")
            responsable_ca = request.user

        appel_offre = AppelOffres.objects.create(
            reference_id=reference_id,  # Fix
            date_debut_prevue_ao=date_debut_prevue_ao,  # Fix
            date_debut_reelle_ao=date_debut_reelle_ao,
            date_fin_prevue_ao=date_fin_prevue_ao,
            date_fin_reelle_ao=date_fin_reelle_ao,
            description_ao=description_ao,  # Fix
            couleur=request.POST.get('couleur', '#007bff'),
            responsable_com=request.user,  # Fix nom
            responsable_ca=responsable_ca,
            statut='en_cours',  # Fix: lowercase
        )

        if prestation_ids:
            prestations = PrestationType.objects.filter(pk__in=prestation_ids)
            appel_offre.prestations.set(prestations)
        
        messages.success(request, "L'appel d'offre a été créé avec succès.")
        return redirect('dashboard')
    
    # Pour GET : render le formulaire
    context = {'prestations': PrestationType.objects.all()}
    return render(request, 'poste/base_commercial.html', context)  # Chemin corrigé


# Obtenir les utilisateurs avec le poste 'CA' par 'Agency' (Ajout @login_required)
@login_required  # Fix sécurité
def get_ca_users_agence(request):
    if request.method == 'GET':
        try:
            agency_id = request.GET.get('agency_id')
            if not agency_id:
                return JsonResponse({'error': 'agency_id est requis.'}, status=400)
            
            ca_users = User.objects.filter(agence_id=agency_id, poste=User.Poste.CA, is_active=True)
            users_data = [{'id': user.id, 'username': user.username, 'email': user.email, 'first_name': user.first_name, 'last_name': user.last_name} for user in ca_users]  # Ajout noms
            return JsonResponse({'users': users_data}, status=200)
        
        except ValueError:  # Pour agency_id non-int
            return JsonResponse({'error': 'agency_id invalide.'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)  # 500 pour vraies erreurs

    return JsonResponse({'error': 'Méthode GET seulement.'}, status=405)


@login_required
def base_commercial_view(request):
    """Render the commercial interface dashboard."""
    if request.user.poste != User.Poste.COMMERCIAL:
        messages.error(request, "Accès refusé : vous n'êtes pas un commercial.")
        return redirect('api/profile')
    
    # Récupérer les personnes avec le poste 'COMMERCIAL'
    utilisateurs_commerciaux = User.objects.filter(poste=User.Poste.COMMERCIAL, is_active=True)

    # Récupérer toutes les prestations
    prestations = PrestationType.objects.all()

    context = {
        'utilisateurs_commerciaux': utilisateurs_commerciaux,
        'prestations': prestations,
        'user': request.user,
    }

    # Récupérer et grouper les AO par statut (seulement ceux du user ou de son agence pour sécurité)
    appels_offres = AppelOffres.objects.filter(responsable_com=request.user).order_by('-created_at')  # Fix nom
    
    # Grouper par statut (fix lowercase)
    statuts = ['en_attente', 'en_cours', 'gagne', 'perdu']  # Fix
    appels_offres_par_statut = {}
    for statut in statuts:
        appels_offres_par_statut[statut] = appels_offres.filter(statut=statut)
    
    context.update({
        'utilisateurs_commerciaux': utilisateurs_commerciaux,
        'prestations': prestations,
        'user': request.user,
        'appels_offres_par_statut': appels_offres_par_statut,
    })
	
    return render(request, 'poste/base_commercial.html', context)