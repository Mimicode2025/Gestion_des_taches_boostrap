from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Tache(models.Model):
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('en_cours', 'En cours'),
        ('termine', 'Terminé'),
    ]

    titre = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_debut = models.DateField()
    date_fin = models.DateField()
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE)

    @property
    def duree(self):
        delta = self.date_fin - self.date_debut
        return max(delta.days, 0)

    @property
    def en_retard(self):
        return self.statut != 'termine' and self.date_fin < timezone.now().date()

    @property
    def couleur_statut(self):
        if self.en_retard:
            return 'danger'
        return {'en_attente': 'secondary', 'en_cours': 'primary', 'termine': 'success'}.get(self.statut, 'secondary')

    def __str__(self):
        return self.titre

    class Meta:
        ordering = ['-date_creation']
