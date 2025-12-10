from django.urls import path, include
from rest_framework import routers
from . import views

router = routers.DefaultRouter()
router.register(r'users', views.UserViewSet)
router.register(r'agencies', views.AgencyViewSet)
router.register(r'prestation-types', views.PrestationTypeViewSet)
router.register(r'appels-offres', views.AppelOffresViewSet)

urlpatterns = [
    path('connexion/', views.connexion_view, name='connexion'),
    path('inscription/', views.inscription_view, name='inscription'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('switch/', views.switch_view, name='switch'),
    path('agencies/', views.agencies_view, name='agencies'),
    path('profil/', views.profil_view, name='profil'),
    path('modifier-profil/', views.modifier_profil_view, name='modifier_profil'),
    path('', include(router.urls)), 

    # Vues AJAX pour commercial (modal et filtres)
    path('create-appel-offre/', views.create_appel_offre, name='create_appel_offre'),
    path('get-ca-users-agence/', views.get_ca_users_agence, name='get_ca_users_agence'),
]
