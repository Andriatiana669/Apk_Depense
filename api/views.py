from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from rest_framework import viewsets, permissions
from .models import User, Agency, PrestationType
from .serializers import UserSerializer, AgencySerializer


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



class UserViewSet(viewsets.ModelViewSet):
	queryset = User.objects.all()
	serializer_class = UserSerializer
	permission_classes = [permissions.AllowAny]


class AgencyViewSet(viewsets.ModelViewSet):
	queryset = Agency.objects.all()
	serializer_class = AgencySerializer
	permission_classes = [permissions.AllowAny]
