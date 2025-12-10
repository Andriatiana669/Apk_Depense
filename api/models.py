from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import ValidationError
import uuid


class Agency(models.Model):
    name = models.CharField(max_length=150, unique=True)
    color = models.CharField(max_length=7, default='#007bff')
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey('User', on_delete=models.SET_NULL, null=True, blank=True, related_name='created_agencies')

    class Meta:
        verbose_name_plural = 'Agences'

    def __str__(self):
        return self.name

    def member_count(self):
        return self.members.count()

    def first_member(self):
        return self.members.order_by('date_joined').first()

    def last_member(self):
        return self.members.order_by('-date_joined').first()


class PrestationType(models.Model):
    """Type de prestation: can be assigned to many users (checkbox list).
    Tracks creation metadata and provides member count.
    """
    name = models.CharField(max_length=150, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey('User', on_delete=models.SET_NULL, null=True, blank=True, related_name='created_prestations')

    class Meta:
        verbose_name = 'Type de prestation'
        verbose_name_plural = 'Types de prestation'

    def __str__(self):
        return self.name

    def member_count(self):
        return self.users.count()


class User(AbstractUser):
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email', 'first_name']

    class Meta:
        verbose_name_plural = 'Utilisateurs'

    # username = pseudo (already present on AbstractUser)
    email = models.EmailField(_('email address'), unique=True)
    first_name = models.CharField(_('prenom'), max_length=150, blank=False)
    last_name = models.CharField(_('nom'), max_length=150, blank=True)

    class Poste(models.TextChoices):
        COMMERCIAL = 'COMM', 'Commercial'
        CA = 'CA', 'CA'
        PROD = 'PROD', 'Prod'

    agence = models.ForeignKey(Agency, on_delete=models.SET_NULL, null=True, blank=True, related_name='members')
    poste = models.CharField(max_length=10, choices=Poste.choices, default=Poste.COMMERCIAL)
    photo = models.ImageField(upload_to='user_photos/', null=True, blank=True)
    prestation_types = models.ManyToManyField('PrestationType', blank=True, related_name='users')

    # last_login and date_joined already provided by AbstractUser

    def __str__(self):
        return f"{self.username} ({self.email})"


class AppelOffres(models.Model):
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('en_cours', 'En cours'),
        ('gagne', 'Gagné'),
        ('perdu', 'Perdu'),
    ]

    ETAPE_CHOICES = [
        ('en_attente', 'En attente'),
        ('en_cours', 'En cours'),
        ('a_decider', 'A décider'),
        ('termine', 'Terminé'),
    ]

    # Ilaina ato @ AO
    reference_id = models.CharField(max_length=100, unique=True)
    prestations = models.ManyToManyField(PrestationType)
    date_debut_prevue_ao = models.DateTimeField(null=True, blank=True, db_index=True)
    date_debut_reelle_ao = models.DateTimeField(null=True, blank=True, db_index=True)
    date_fin_prevue_ao = models.DateTimeField(null=True, blank=True, db_index=True)
    date_fin_reelle_ao = models.DateTimeField(null=True, blank=True, db_index=True)
    responsable_com = models.ForeignKey('User', on_delete=models.CASCADE, related_name='responsable_commercials')
    responsable_ca = models.ForeignKey('User', on_delete=models.CASCADE, related_name='responsable_appels_offres')
    description_ao = models.TextField(blank=True)  # Renommé
    couleur = models.CharField(max_length=7, default='#007bff')

    # Ilaina ato @ CA - Terrain France
    date_debut_prevue_tf = models.DateTimeField(null=True, blank=True, db_index=True)
    date_debut_reelle_tf = models.DateTimeField(null=True, blank=True, db_index=True)
    date_fin_prevue_tf = models.DateTimeField(null=True, blank=True, db_index=True)
    date_fin_reelle_tf = models.DateTimeField(null=True, blank=True, db_index=True)
    agence_ca_all = models.ForeignKey(Agency, on_delete=models.SET_NULL, null=True, blank=True, related_name='appel_offres_tf')
    responsable_prod_all = models.ForeignKey('User', on_delete=models.CASCADE, related_name='responsable_productions_tf')
    commentaire_fin_tf = models.TextField(blank=True)

    # Ilaina ato @ CA - Traitement France
    date_debut_prevue_traitement_f = models.DateTimeField(null=True, blank=True, db_index=True)
    date_debut_reelle_traitement_f = models.DateTimeField(null=True, blank=True, db_index=True)
    date_fin_prevue_traitement_f = models.DateTimeField(null=True, blank=True, db_index=True)
    date_fin_reelle_traitement_f = models.DateTimeField(null=True, blank=True, db_index=True)
    commentaire_fin_traitement_f = models.TextField(blank=True)

    # Ilaina ato @ CA - Envoie à Madagascar
    date_envoie_mada = models.DateTimeField(null=True, blank=True, db_index=True)
    date_livraison_mada = models.DateTimeField(null=True, blank=True, db_index=True)
    etape_envoie_mada = models.CharField(max_length=20, choices=ETAPE_CHOICES, default='en_attente')
    info_supplementaire_envoie_mada = models.TextField(blank=True)
    commentaire_envoie_mada = models.TextField(blank=True)

    # Ilaina ato @ CA - Reception à Madagascar
    date_reception_mada = models.DateTimeField(null=True, blank=True, db_index=True)
    commentaire_retour_envoie_mada = models.TextField(blank=True)

    # Ilaina ato @ CA - Reprise en France
    date_debut_prevu_rpf = models.DateTimeField(null=True, blank=True, db_index=True)
    date_debut_reelle_rpf = models.DateTimeField(null=True, blank=True, db_index=True)
    date_fin_prevue_rpf = models.DateTimeField(null=True, blank=True, db_index=True)
    date_fin_reelle_rpf = models.DateTimeField(null=True, blank=True, db_index=True)
    etape_rpf = models.CharField(max_length=20, choices=ETAPE_CHOICES, default='en_attente')
    commentaire_fin_rpf = models.TextField(blank=True)

    # Ilaina ato @ PROD - Production Madagascar
    date_debut_prevue_prod_m = models.DateTimeField(null=True, blank=True, db_index=True)
    date_debut_reelle_prod_m = models.DateTimeField(null=True, blank=True, db_index=True)
    date_fin_prevue_prod_m = models.DateTimeField(null=True, blank=True, db_index=True)
    date_fin_reelle_prod_m = models.DateTimeField(null=True, blank=True, db_index=True)
    date_envoie_mada_en_france = models.DateTimeField(null=True, blank=True, db_index=True)
    etape_prod_m = models.CharField(max_length=20, choices=ETAPE_CHOICES, default='en_attente')
    commentaire_fin_prod_m = models.TextField(blank=True)

    # Ilaina ato @ CA - Livraison A Valider
    date_debut_prevu_livraison_avalider = models.DateTimeField(null=True, blank=True, db_index=True)
    date_debut_reelle_livraison_avalider = models.DateTimeField(null=True, blank=True, db_index=True)
    date_fin_prevue_livraison_avalider = models.DateTimeField(null=True, blank=True, db_index=True)
    date_fin_reelle_livraison_avalider = models.DateTimeField(null=True, blank=True, db_index=True)
    date_envoie_france_en_mada = models.DateTimeField(null=True, blank=True, db_index=True) 
    commentaire_fin_livraison_avalider = models.TextField(blank=True) 

    # Ilaina ato @ PROD - Reprise Livraison Madagascar
    date_debut_prevue_rlm = models.DateTimeField(null=True, blank=True, db_index=True)
    date_debut_reelle_rlm = models.DateTimeField(null=True, blank=True, db_index=True)
    date_fin_prevue_rlm = models.DateTimeField(null=True, blank=True, db_index=True)
    date_fin_reelle_rlm = models.DateTimeField(null=True, blank=True, db_index=True)
    etape_rlm = models.CharField(max_length=20, choices=ETAPE_CHOICES, default='en_attente')
    commentaire_fin_rlm = models.TextField(blank=True)

    # Ilaina @ rehetra
    nom_affaire = models.CharField(max_length=200, blank=True, null=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_appels_offres')
    updated_at = models.DateTimeField(auto_now=True)
    
    def clean(self):
        # Validation basique des dates (ex. fin > début pour AO)
        if self.date_debut_prevue_ao and self.date_fin_prevue_ao:
            if self.date_fin_prevue_ao <= self.date_debut_prevue_ao:
                raise ValidationError("La date de fin prévue doit être postérieure à la date de début prévue.")
        # Ajoute d'autres validations si besoin (ex. pour TF, etc.)

    def __str__(self):
        return self.reference_id 
    
    class Meta:
        verbose_name = 'Appel d\'Offres'
        verbose_name_plural = 'Appels d\'Offres'