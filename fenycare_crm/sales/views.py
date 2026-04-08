from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Sum, Count
from django.utils import timezone

from .models import Opportunite, Devis, LigneDevis, Interaction, Prospect
from .forms import (
    OpportuniteForm, DevisForm, LigneDevisFormSet,
    InteractionForm, ProspectForm, TransitionStatutForm
)


# ─────────────────────────────────────────
# UTILITAIRES
# ─────────────────────────────────────────

def _calcul_taux_conversion():
    total = Opportunite.objects.exclude(statut='qualification').count()
    if total == 0:
        return 0
    gagnees = Opportunite.objects.filter(statut='gagnee').count()
    return round(gagnees / total * 100, 1)


# ─────────────────────────────────────────
# PIPELINE
# ─────────────────────────────────────────

@login_required
def pipeline(request):
    statuts = ['qualification', 'proposition', 'negociation', 'gagnee', 'perdue']
    q = request.GET.get('q', '')
    commercial_id = request.GET.get('commercial', '')

    qs = Opportunite.objects.select_related('prospect', 'commercial')
    if q:
        qs = qs.filter(Q(titre__icontains=q) | Q(prospect__nom__icontains=q))
    if commercial_id:
        qs = qs.filter(commercial_id=commercial_id)

    colonnes = {}
    for statut in statuts:
        opps = qs.filter(statut=statut)
        colonnes[statut] = {
            'label': dict(Opportunite.STATUT_CHOICES)[statut],
            'opportunites': opps,
            'total': opps.aggregate(t=Sum('montant_estime'))['t'] or 0,
            'count': opps.count(),
        }

    stats = {
        'total_pipeline': qs.exclude(statut__in=['gagnee', 'perdue'])
                            .aggregate(t=Sum('montant_estime'))['t'] or 0,
        'gagnees_mois': Opportunite.objects.filter(
            statut='gagnee',
            date_modification__month=timezone.now().month
        ).aggregate(t=Sum('montant_estime'))['t'] or 0,
        'taux_conversion': _calcul_taux_conversion(),
        'en_retard': qs.filter(
            date_cloture_prevue__lt=timezone.now().date()
        ).exclude(statut__in=['gagnee', 'perdue']).count(),
    }

    return render(request, 'sales/pipeline.html', {
        'colonnes': colonnes,
        'statuts': statuts,
        'stats': stats,
        'q': q,
    })


# ─────────────────────────────────────────
# PROSPECTS
# ─────────────────────────────────────────

@login_required
def prospect_list(request):
    qs = Prospect.objects.select_related('commercial').all()
    q = request.GET.get('q', '')
    statut = request.GET.get('statut', '')
    if q:
        qs = qs.filter(Q(nom__icontains=q) | Q(email__icontains=q) | Q(entreprise__icontains=q))
    if statut:
        qs = qs.filter(statut=statut)
    return render(request, 'sales/prospect_list.html', {
        'prospects': qs, 'q': q, 'statut': statut,
        'statut_choices': Prospect.STATUS_CHOICES,
    })


@login_required
def prospect_create(request):
    form = ProspectForm(request.POST or None)
    if form.is_valid():
        prospect = form.save(commit=False)
        if not prospect.commercial:
            prospect.commercial = request.user
        prospect.save()
        messages.success(request, f"Prospect « {prospect.nom_complet} » créé.")
        return redirect('sales:pipeline')
    return render(request, 'sales/prospect_form.html', {'form': form, 'action': 'Créer'})


@login_required
def prospect_edit(request, pk):
    prospect = get_object_or_404(Prospect, pk=pk)
    form = ProspectForm(request.POST or None, instance=prospect)
    if form.is_valid():
        form.save()
        messages.success(request, "Prospect mis à jour.")
        return redirect('sales:pipeline')
    return render(request, 'sales/prospect_form.html', {'form': form, 'prospect': prospect, 'action': 'Modifier'})


# ─────────────────────────────────────────
# OPPORTUNITÉS
# ─────────────────────────────────────────

@login_required
def opportunite_list(request):
    qs = Opportunite.objects.select_related('prospect', 'commercial').all()
    q = request.GET.get('q', '')
    statut = request.GET.get('statut', '')
    if q:
        qs = qs.filter(Q(titre__icontains=q) | Q(prospect__nom__icontains=q))
    if statut:
        qs = qs.filter(statut=statut)
    return render(request, 'sales/opportunite_list.html', {
        'opportunites': qs, 'q': q, 'statut': statut,
        'statut_choices': Opportunite.STATUT_CHOICES,
    })


@login_required
def opportunite_detail(request, pk):
    opp = get_object_or_404(Opportunite, pk=pk)
    interactions = opp.interactions.select_related('commercial').all()
    devis = opp.devis.all()
    return render(request, 'sales/opportunite_detail.html', {
        'opp': opp,
        'interactions': interactions,
        'devis': devis,
        'transitions_possibles': Opportunite.TRANSITIONS_VALIDES.get(opp.statut, []),
    })


@login_required
def opportunite_create(request):
    form = OpportuniteForm(request.POST or None)
    if form.is_valid():
        opp = form.save(commit=False)
        if not opp.commercial:
            opp.commercial = request.user
        opp.save()
        messages.success(request, f"Opportunité « {opp.titre} » créée.")
        return redirect('sales:opportunite_detail', pk=opp.pk)
    return render(request, 'sales/opportunite_form.html', {'form': form, 'action': 'Créer'})


@login_required
def opportunite_edit(request, pk):
    opp = get_object_or_404(Opportunite, pk=pk)
    form = OpportuniteForm(request.POST or None, instance=opp)
    if form.is_valid():
        form.save()
        messages.success(request, "Opportunité mise à jour.")
        return redirect('sales:opportunite_detail', pk=opp.pk)
    return render(request, 'sales/opportunite_form.html', {'form': form, 'opp': opp, 'action': 'Modifier'})


@login_required
def opportunite_delete(request, pk):
    opp = get_object_or_404(Opportunite, pk=pk)
    if request.method == 'POST':
        titre = opp.titre
        opp.delete()
        messages.success(request, f"Opportunité « {titre} » supprimée.")
        return redirect('sales:pipeline')
    return render(request, 'sales/opportunite_confirm_delete.html', {'opp': opp})


@login_required
def opportunite_transition(request, pk):
    opp = get_object_or_404(Opportunite, pk=pk)
    if request.method == 'POST':
        nouveau_statut = request.POST.get('nouveau_statut')
        if opp.peut_transitionner_vers(nouveau_statut):
            opp.statut = nouveau_statut
            opp.save()
            messages.success(request, f"Statut mis à jour : {dict(Opportunite.STATUT_CHOICES)[nouveau_statut]}")
        else:
            messages.error(request, "Transition de statut invalide.")
    if request.headers.get('HX-Request'):
        return render(request, 'sales/partials/opportunite_statut_badge.html', {'opp': opp})
    return redirect('sales:opportunite_detail', pk=opp.pk)


# ─────────────────────────────────────────
# DEVIS
# ─────────────────────────────────────────

@login_required
def devis_list(request):
    qs = Devis.objects.select_related('opportunite__prospect').all()
    statut = request.GET.get('statut', '')
    if statut:
        qs = qs.filter(statut=statut)
    return render(request, 'sales/devis_list.html', {
        'devis_list': qs, 'statut': statut,
        'statut_choices': Devis.STATUT_CHOICES,
    })


@login_required
def devis_detail(request, pk):
    devis = get_object_or_404(Devis.objects.prefetch_related('lignes'), pk=pk)
    return render(request, 'sales/devis_detail.html', {'devis': devis})


@login_required
def devis_create(request, opportunite_pk=None):
    initial = {}
    if opportunite_pk:
        opp = get_object_or_404(Opportunite, pk=opportunite_pk)
        initial['opportunite'] = opp
    form = DevisForm(request.POST or None, initial=initial)
    formset = LigneDevisFormSet(request.POST or None)
    if form.is_valid() and formset.is_valid():
        devis = form.save(commit=False)
        devis.cree_par = request.user
        devis.save()
        formset.instance = devis
        formset.save()
        messages.success(request, f"Devis {devis.reference} créé.")
        return redirect('sales:devis_detail', pk=devis.pk)
    return render(request, 'sales/devis_form.html', {
        'form': form, 'formset': formset, 'action': 'Créer'
    })


@login_required
def devis_edit(request, pk):
    devis = get_object_or_404(Devis, pk=pk)
    form = DevisForm(request.POST or None, instance=devis)
    formset = LigneDevisFormSet(request.POST or None, instance=devis)
    if form.is_valid() and formset.is_valid():
        form.save()
        formset.save()
        messages.success(request, "Devis mis à jour.")
        return redirect('sales:devis_detail', pk=devis.pk)
    return render(request, 'sales/devis_form.html', {
        'form': form, 'formset': formset, 'devis': devis, 'action': 'Modifier'
    })


@login_required
def devis_changer_statut(request, pk):
    devis = get_object_or_404(Devis, pk=pk)
    if request.method == 'POST':
        nouveau = request.POST.get('statut')
        if nouveau in dict(Devis.STATUT_CHOICES):
            devis.statut = nouveau
            devis.save()
            messages.success(request, f"Statut : {dict(Devis.STATUT_CHOICES)[nouveau]}")
    return redirect('sales:devis_detail', pk=devis.pk)


# ─────────────────────────────────────────
# INTERACTIONS
# ─────────────────────────────────────────

@login_required
def interaction_create(request, prospect_pk=None):
    initial = {}
    if prospect_pk:
        initial['prospect'] = get_object_or_404(Prospect, pk=prospect_pk)
    form = InteractionForm(request.POST or None, initial=initial)
    if form.is_valid():
        interaction = form.save(commit=False)
        if not interaction.commercial:
            interaction.commercial = request.user
        interaction.save()
        messages.success(request, "Interaction enregistrée.")
        if request.headers.get('HX-Request'):
            interactions = interaction.prospect.interactions.all()
            return render(request, 'sales/partials/interactions_list.html',
                          {'interactions': interactions})
        if interaction.opportunite:
            return redirect('sales:opportunite_detail', pk=interaction.opportunite.pk)
        return redirect('sales:pipeline')
    return render(request, 'sales/interaction_form.html', {'form': form})


# ─────────────────────────────────────────
# HTMX / API
# ─────────────────────────────────────────

@login_required
def htmx_kanban_card(request, pk):
    opp = get_object_or_404(Opportunite, pk=pk)
    return render(request, 'sales/partials/kanban_card.html', {'opp': opp})


@login_required
def htmx_search_prospects(request):
    q = request.GET.get('q', '')
    prospects = []
    if q:
        prospects = Prospect.objects.filter(
            Q(nom__icontains=q) | Q(email__icontains=q) | Q(entreprise__icontains=q)
        )[:10]
    return render(request, 'sales/partials/prospects_search_results.html',
                  {'prospects': prospects, 'q': q})


@login_required
def stats_pipeline_json(request):
    data = {
        'par_statut': list(
            Opportunite.objects.values('statut').annotate(
                count=Count('id'), total=Sum('montant_estime')
            )
        ),
        'total_pipeline': float(
            Opportunite.objects.exclude(statut__in=['gagnee', 'perdue'])
            .aggregate(t=Sum('montant_estime'))['t'] or 0
        ),
        'taux_conversion': _calcul_taux_conversion(),
    }
    return JsonResponse(data)