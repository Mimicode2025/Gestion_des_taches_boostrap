import json
from datetime import timedelta, date

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .models import Tache
from .forms import TacheForm


# ──────────────────────────── AUTH ────────────────────────────

def register(request):
    if request.method == "POST":
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()
        password2 = request.POST.get('password2', '').strip()
        if not username or not password:
            return render(request, 'register.html', {"erreur": "Tous les champs sont obligatoires."})
        if password != password2:
            return render(request, 'register.html', {"erreur": "Les mots de passe ne correspondent pas."})
        try:
            User.objects.create_user(username=username, password=password)
        except Exception:
            return render(request, 'register.html', {"erreur": "Ce nom d'utilisateur est déjà pris."})
        return redirect('login')
    return render(request, 'register.html')


def user_login(request):
    if request.method == "POST":
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'login.html', {"erreur": "Identifiants incorrects."})
    return render(request, 'login.html')


def user_logout(request):
    logout(request)
    return redirect('login')


# ──────────────────────────── DASHBOARD ──────────────────────

@login_required
def dashboard(request):
    taches = Tache.objects.filter(utilisateur=request.user)
    total = taches.count()
    terminees = taches.filter(statut='termine').count()
    en_cours = taches.filter(statut='en_cours').count()
    en_attente = taches.filter(statut='en_attente').count()
    progression = round((terminees / total) * 100) if total > 0 else 0
    return render(request, "dashboard.html", {
        "total": total,
        "terminees": terminees,
        "en_cours": en_cours,
        "en_attente": en_attente,
        "progression": progression,
        "taches_recentes": taches[:5],
    })


# ──────────────────────────── TACHES CRUD ────────────────────

@login_required
def liste_taches(request):
    taches = Tache.objects.filter(utilisateur=request.user)
    filtre = request.GET.get('statut')
    if filtre in ('en_attente', 'en_cours', 'termine'):
        taches = taches.filter(statut=filtre)
    return render(request, "liste_taches.html", {
        "taches": taches,
        "filtre_actif": filtre,
    })


@login_required
def ajouter_tache(request):
    if request.method == "POST":
        form = TacheForm(request.POST)
        if form.is_valid():
            tache = form.save(commit=False)
            tache.utilisateur = request.user
            tache.save()
            return redirect("liste_taches")
    else:
        form = TacheForm()
    return render(request, "form_tache.html", {"form": form, "titre_page": "Ajouter une tâche"})


@login_required
def modifier_tache(request, id):
    tache = get_object_or_404(Tache, id=id, utilisateur=request.user)
    if request.method == "POST":
        form = TacheForm(request.POST, instance=tache)
        if form.is_valid():
            form.save()
            return redirect("liste_taches")
    else:
        form = TacheForm(instance=tache)
    return render(request, "form_tache.html", {"form": form, "titre_page": "Modifier la tâche"})


@login_required
def supprimer_tache(request, id):
    tache = get_object_or_404(Tache, id=id, utilisateur=request.user)
    tache.delete()
    return redirect("liste_taches")


@login_required
@require_POST
def changer_statut(request, id):
    tache = get_object_or_404(Tache, id=id, utilisateur=request.user)
    try:
        data = json.loads(request.body)
        nouveau_statut = data.get('statut')
    except (json.JSONDecodeError, AttributeError):
        return JsonResponse({"error": "Données invalides"}, status=400)
    if nouveau_statut not in ('en_attente', 'en_cours', 'termine'):
        return JsonResponse({"error": "Statut invalide"}, status=400)
    tache.statut = nouveau_statut
    tache.save()
    return JsonResponse({"ok": True, "statut": nouveau_statut})


# ──────────────────────────── CALENDRIER ─────────────────────

@login_required
def calendrier(request):
    today = date.today()
    offset = request.GET.get('offset', 0)
    try:
        offset = int(offset)
    except ValueError:
        offset = 0
    lundi = today - timedelta(days=today.weekday()) + timedelta(weeks=offset)
    jours = []
    for i in range(7):
        jour = lundi + timedelta(days=i)
        taches_jour = Tache.objects.filter(
            utilisateur=request.user,
            date_debut__lte=jour,
            date_fin__gte=jour,
        )
        jours.append({"date": jour, "taches": taches_jour})
    return render(request, "calendrier.html", {
        "jours": jours,
        "offset": offset,
        "lundi": lundi,
        "dimanche": lundi + timedelta(days=6),
    })
