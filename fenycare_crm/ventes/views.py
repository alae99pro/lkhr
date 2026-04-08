from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import date

from .models import Opportunite, Devis, LigneDevis, InteractionCommerciale
from .forms import (OpportuniteForm, TransitionStatutForm,
                    DevisForm, LigneDevisFormSet, InteractionForm)


# ─── Pipeline Kanban ──────────────────────────────────────────────────────────

@login_required
def pipeline(request):
    qs = Opportunite.objects.select_related('client', 'prospect', 'commercial')

    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(Q(nom__icontains=q) | Q(client__nom__icontains=q))

    colonnes = {}
    for code, label in Opportunite.STATUTS:
        colonnes[code] = {
            'label':        label,
            'opportunites': qs.filter(statut=code),
        }

    aujourd_hui = date.today()
    premier_du_mois = aujourd_hui.replace(day=1)

    stats = {
        'total_pipeline': qs.exclude(statut__in=['gagnee', 'perdue'])
                            .aggregate(total=Sum('montant'))['total'] or 0,
        'ca_gagne_mois':  qs.filter(statut='gagnee', date_maj__date__gte=premier_du_mois)
                            .aggregate(total=Sum('montant'))['total'] or 0,
        'taux_conversion': _taux_conversion(qs),
        'en_retard':      sum(1 for o in qs.exclude(statut__in=['gagnee', 'perdue'])
                              if o.est_en_retard),
    }

    return render(request, 'ventes/pipeline.html', {
        'colonnes': colonnes,
        'stats':    stats,
        'q':        q,
    })


def _taux_conversion(qs):
    total = qs.filter(statut__in=['gagnee', 'perdue']).count()
    if total == 0:
        return 0
    gagnes = qs.filter(statut='gagnee').count()
    return round(gagnes / total * 100, 1)


# ─── Opportunités ─────────────────────────────────────────────────────────────

@login_required
def opportunite_create(request):
    form = OpportuniteForm(request.POST or None)
    if form.is_valid():
        opp = form.save(commit=False)
        opp.commercial = request.user
        opp.save()
        messages.success(request, "Opportunité créée.")
        return redirect('ventes:pipeline')
    return render(request, 'ventes/opportunite_form.html', {'form': form, 'titre': 'Nouvelle opportunité'})


@login_required
def opportunite_detail(request, pk):
    opp          = get_object_or_404(Opportunite, pk=pk)
    interactions = opp.interactions.select_related('auteur')
    devis_list   = opp.devis.all()
    inter_form   = InteractionForm()
    trans_form   = TransitionStatutForm(opportunite=opp)

    return render(request, 'ventes/opportunite_detail.html', {
        'opp':          opp,
        'interactions': interactions,
        'devis_list':   devis_list,
        'inter_form':   inter_form,
        'trans_form':   trans_form,
    })


@login_required
def opportunite_edit(request, pk):
    opp  = get_object_or_404(Opportunite, pk=pk)
    form = OpportuniteForm(request.POST or None, instance=opp)
    if form.is_valid():
        form.save()
        messages.success(request, "Opportunité mise à jour.")
        return redirect('ventes:opportunite_detail', pk=pk)
    return render(request, 'ventes/opportunite_form.html', {'form': form, 'titre': 'Modifier l\'opportunité'})


@login_required
def opportunite_delete(request, pk):
    opp = get_object_or_404(Opportunite, pk=pk)
    if request.method == 'POST':
        opp.delete()
        messages.success(request, "Opportunité supprimée.")
        return redirect('ventes:pipeline')
    return render(request, 'ventes/confirm_delete.html', {'objet': opp})


@login_required
def opportunite_transition(request, pk):
    opp = get_object_or_404(Opportunite, pk=pk)
    if request.method == 'POST':
        form = TransitionStatutForm(request.POST, opportunite=opp)
        if form.is_valid():
            nouveau = form.cleaned_data['nouveau_statut']
            if opp.peut_transitionner_vers(nouveau):
                opp.statut = nouveau
                opp.save()
                messages.success(request, f"Statut mis à jour : {opp.get_statut_display()}")
            else:
                messages.error(request, "Transition non autorisée.")
    return redirect('ventes:opportunite_detail', pk=pk)


# ─── Interactions ─────────────────────────────────────────────────────────────

@login_required
def interaction_add(request, opp_pk):
    opp = get_object_or_404(Opportunite, pk=opp_pk)
    if request.method == 'POST':
        form = InteractionForm(request.POST)
        if form.is_valid():
            inter = form.save(commit=False)
            inter.opportunite = opp
            inter.auteur      = request.user
            inter.save()
            messages.success(request, "Interaction enregistrée.")
    return redirect('ventes:opportunite_detail', pk=opp_pk)


@login_required
def interaction_delete(request, pk):
    inter = get_object_or_404(InteractionCommerciale, pk=pk)
    opp_pk = inter.opportunite_id
    if request.method == 'POST':
        inter.delete()
        messages.success(request, "Interaction supprimée.")
    return redirect('ventes:opportunite_detail', pk=opp_pk)


# ─── Devis ────────────────────────────────────────────────────────────────────

@login_required
def devis_create(request, opp_pk):
    opp     = get_object_or_404(Opportunite, pk=opp_pk)
    form    = DevisForm(request.POST or None)
    formset = LigneDevisFormSet(request.POST or None)

    if request.method == 'POST' and form.is_valid() and formset.is_valid():
        devis          = form.save(commit=False)
        devis.opportunite = opp
        devis.cree_par    = request.user
        devis.save()
        formset.instance = devis
        formset.save()
        messages.success(request, f"Devis {devis.reference} créé.")
        return redirect('ventes:devis_detail', pk=devis.pk)

    return render(request, 'ventes/devis_form.html', {
        'form':    form,
        'formset': formset,
        'opp':     opp,
        'titre':   'Nouveau devis',
    })


@login_required
def devis_detail(request, pk):
    devis = get_object_or_404(Devis.objects.prefetch_related('lignes'), pk=pk)
    return render(request, 'ventes/devis_detail.html', {'devis': devis})


@login_required
def devis_edit(request, pk):
    devis   = get_object_or_404(Devis, pk=pk)
    form    = DevisForm(request.POST or None, instance=devis)
    formset = LigneDevisFormSet(request.POST or None, instance=devis)

    if request.method == 'POST' and form.is_valid() and formset.is_valid():
        form.save()
        formset.save()
        messages.success(request, "Devis mis à jour.")
        return redirect('ventes:devis_detail', pk=pk)

    return render(request, 'ventes/devis_form.html', {
        'form':    form,
        'formset': formset,
        'opp':     devis.opportunite,
        'titre':   f'Modifier {devis.reference}',
    })


@login_required
def devis_delete(request, pk):
    devis = get_object_or_404(Devis, pk=pk)
    opp_pk = devis.opportunite_id
    if request.method == 'POST':
        devis.delete()
        messages.success(request, "Devis supprimé.")
        return redirect('ventes:opportunite_detail', pk=opp_pk)
    return render(request, 'ventes/confirm_delete.html', {'objet': devis})