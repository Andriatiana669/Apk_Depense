from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _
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
        ('EN_ATTENTE', 'En attente'),
        ('EN_COURS', 'En cours'),
        ('GAGNE', 'Gagné'),
        ('PERDU', 'Perdu'),
    ]

    ETAPE_CHOICES = [
        ('en_attente', 'En attente'),
        ('en_cours', 'En cours'),
        ('a_décider', 'A décider'),
        ('termine', 'Terminé'),
    ]

    # Ilaina ato @ AO
    reference_ID = models.CharField(max_length=100, unique=True)
    prestations = models.ManyToManyField(PrestationType)
    date_debut_prevue_AO = models.DateTimeField(null=True, blank=True)
    date_debut_reelle_AO = models.DateTimeField(null=True, blank=True)
    date_fin_prevue_AO = models.DateTimeField(null=True, blank=True)
    date_fin_reelle_AO = models.DateTimeField(null=True, blank=True)
    responsable_COM = models.ForeignKey('User', on_delete=models.CASCADE, related_name='responsable_commercials')
    responsable_CA = models.ForeignKey('User', on_delete=models.CASCADE, related_name='responsable_appels_offres')
    description_AO = models.TextField(blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    couleur = models.CharField(max_length=7, default='#007bff')

    # Ilaina ato @ CA - Terrain France
    date_debut_prevue_TF = models.DateTimeField(null=True, blank=True)
    date_debut_reelle_TF = models.DateTimeField(null=True, blank=True)
    date_fin_prevue_TF = models.DateTimeField(null=True, blank=True)
    date_fin_reelle_TF = models.DateTimeField(null=True, blank=True)
    agence_ca_All = models.ForeignKey(Agency, on_delete=models.SET_NULL, null=True, blank=True, related_name='appel_offres_TF')
    responsable_prod_All = models.ForeignKey('User', on_delete=models.CASCADE, related_name='responsable_productions_TF')
    commentaire_Fin_TF = models.TextField(blank=True)

    # Ilaina ato @ CA - Traitement France
    date_debut_prevue_TraitementF = models.DateTimeField(null=True, blank=True)
    date_debut_reelle_TraitementF = models.DateTimeField(null=True, blank=True)
    date_fin_prevue_TraitementF = models.DateTimeField(null=True, blank=True)
    date_fin_reelle_TraitementF = models.DateTimeField(null=True, blank=True)
    commentaire_Fin_TraitementF = models.TextField(blank=True)

    # Ilaina ato @ CA - Envoie à Madagascar
    date_envoie_Mada = models.DateTimeField(null=True, blank=True)
    date_livraison_Mada = models.DateTimeField(null=True, blank=True)
    etape_envoie_Mada = models.CharField(max_length=20, choices=ETAPE_CHOICES, default='en_attente')
    info_supplementaire_EnvoieMada = models.TextField(blank=True)
    commentaire_EnvoieMada = models.TextField(blank=True)



    # Ilaina ato @ CA - Reception à Madagascar
    date_reception_Mada = models.DateTimeField(null=True, blank=True)
    commentaire_Retour_EnvoieMada = models.TextField(blank=True)


    # Ilaina ato @ CA - Reprise en France
    date_debut_prevu_RPF = models.DateTimeField(null=True, blank=True)
    date_debut_reelle_RPF = models.DateTimeField(null=True, blank=True)
    date_fin_prevue_RPF = models.DateTimeField(null=True, blank=True)
    date_fin_reelle_RPF = models.DateTimeField(null=True, blank=True)
    etape_RPF = models.CharField(max_length=20, choices=ETAPE_CHOICES, default='en_attente')
    commentaire_Fin_RPF = models.TextField(blank=True)

    # Ilaina ato @ PROD - Production Madagascar
    date_debut_prevue_ProdM = models.DateTimeField(null=True, blank=True)
    date_debut_reelle_ProdM = models.DateTimeField(null=True, blank=True)
    date_fin_prevue_ProdM = models.DateTimeField(null=True, blank=True)
    date_fin_reelle_ProdM = models.DateTimeField(null=True, blank=True)
    date_envoie_Mada_en_France = models.DateTimeField(null=True, blank=True) # Ilay alefa any @ France ho tsaraina
    etape_ProdM = models.CharField(max_length=20, choices=ETAPE_CHOICES, default='en_attente')
    commentaire_Fin_ProdM = models.TextField(blank=True)

    # Ilaina ato @ CA - Livraison A Valider
    date_debut_prevu_livraison_AValider = models.DateTimeField(null=True, blank=True)
    date_debut_reelle_livraison_AValider = models.DateTimeField(null=True, blank=True)
    date_fin_prevue_livraison_AValider = models.DateTimeField(null=True, blank=True)
    date_fin_reelle_livraison_AValider = models.DateTimeField(null=True, blank=True)
    date_envoie_France_en_Mada = models.DateTimeField(null=True, blank=True) # Ilay alefa any @ Mada fa avy notsaraina
    etape_livraison_AValider = models.CharField(max_length=20, choices=ETAPE_CHOICES, default='en_attente')
    commentaire_Fin_livraison_AValider = models.TextField(blank=True)


    # Ilaina ato @ PROD - Reprise Livraison Madagascar
    date_debut_prevue_RLM = models.DateTimeField(null=True, blank=True)
    date_debut_reelle_RLM = models.DateTimeField(null=True, blank=True)
    date_fin_prevue_RLM = models.DateTimeField(null=True, blank=True)
    date_fin_reelle_RLM = models.DateTimeField(null=True, blank=True)
    etape_RLM = models.CharField(max_length=20, choices=ETAPE_CHOICES, default='en_attente')
    commentaire_Fin_RLM = models.TextField(blank=True)

    #Ilaina @ rehetra
    nom_affaire = models.CharField(max_length=200, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_appels_offres')
    updated_at = models.DateTimeField(auto_now=True)
    

    def __str__(self):
        return self.reference_ID
    
    class Meta:
        verbose_name = 'Appel d\'Offres'
        verbose_name_plural = 'Appels d\'Offres'