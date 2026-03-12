from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name="dashboard"),
    path('taches/', views.liste_taches, name="liste_taches"),
    path('taches/ajouter/', views.ajouter_tache, name="ajouter_tache"),
    path('taches/modifier/<int:id>/', views.modifier_tache, name="modifier_tache"),
    path('taches/supprimer/<int:id>/', views.supprimer_tache, name="supprimer_tache"),
    path('taches/statut/<int:id>/', views.changer_statut, name="changer_statut"),
    path('calendrier/', views.calendrier, name="calendrier"),
    path('login/', views.user_login, name="login"),
    path('logout/', views.user_logout, name="logout"),
    path('register/', views.register, name="register"),
]
