from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone
from django.http import JsonResponse

from .models import Campagne, Segment, Contact, Newsletter, Lead, FormulaireLead, EnvoiEmail
from .forms import (CampagneForm, SegmentForm, ContactForm, NewsletterForm,
                    LeadForm, FormulaireLeadForm, LeadPublicForm)


# ─────────────────────────────────────────────
# DASHBOARD
# ─────────────────────────────────────────────

@login_required
def dashboard(request):
    stats = {
        'total_campagnes': Campagne.objects.count(),
        'campagnes_actives': Campagne.objects.filter(statut='en_cours').count(),
        'total_contacts': Contact.objects.count(),
        'contacts_actifs': Contact.objects.filter(statut='actif').count(),
        'total_leads': Lead.objects.count(),
        'leads_nouveaux': Lead.objects.filter(statut='nouveau').count(),
        'leads_convertis': Lead.objects.filter(statut='converti').count(),
        'total_newsletters': Newsletter.objects.count(),
        'total_segments': Segment.objects.count(),
    }
    campagnes_recentes = Campagne.objects.order_by('-date_creation')[:5]
    leads_recents = Lead.objects.order_by('-date_creation')[:5]
    context = {
        'stats': stats,
        'campagnes_recentes': campagnes_recentes,
        'leads_recents': leads_recents,
    }
    return render(request, 'marketing/dashboard.html', context)


# ─────────────────────────────────────────────
# CAMPAGNES
# ─────────────────────────────────────────────

@login_required
def campagne_list(request):
    campagnes = Campagne.objects.all()
    statut_filter = request.GET.get('statut', '')
    type_filter = request.GET.get('type', '')
    search = request.GET.get('q', '')

    if statut_filter:
        campagnes = campagnes.filter(statut=statut_filter)
    if type_filter:
        campagnes = campagnes.filter(type_campagne=type_filter)
    if search:
        campagnes = campagnes.filter(Q(nom__icontains=search) | Q(description__icontains=search))

    context = {
        'campagnes': campagnes,
        'statut_filter': statut_filter,
        'type_filter': type_filter,
        'search': search,
        'statut_choices': Campagne.STATUT_CHOICES,
        'type_choices': Campagne.TYPE_CHOICES,
"""
Marketing views
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator

from .models import Campagne, EmailEnvoye, SequenceEmail
from .forms import CampagneForm


@login_required
def campagne_list(request):
    """Liste des campagnes marketing"""
    campagnes = Campagne.objects.all()
    
    # Filtres
    statut = request.GET.get('statut', '')
    search = request.GET.get('search', '')
    
    if statut:
        campagnes = campagnes.filter(statut=statut)
    
    if search:
        campagnes = campagnes.filter(
            Q(nom__icontains=search) |
            Q(description__icontains=search)
        )
    
    # Pagination
    paginator = Paginator(campagnes, 15)
    page = request.GET.get('page', 1)
    campagnes_page = paginator.get_page(page)
    
    # Statistiques
    stats = {
        'total': Campagne.objects.count(),
        'actives': Campagne.objects.filter(statut='active').count(),
        'planifiees': Campagne.objects.filter(statut='planifiee').count(),
        'terminees': Campagne.objects.filter(statut='terminee').count(),
    }
    
    context = {
        'campagnes': campagnes_page,
        'stats': stats,
        'statut': statut,
        'search': search,
    }
    return render(request, 'marketing/campagne_list.html', context)


@login_required
def campagne_detail(request, pk):
    campagne = get_object_or_404(Campagne, pk=pk)
    leads = campagne.leads.all()
    newsletters = campagne.newsletters.all()
    context = {
        'campagne': campagne,
        'leads': leads,
        'newsletters': newsletters,
    """Détail d'une campagne"""
    campagne = get_object_or_404(Campagne, pk=pk)
    emails = campagne.emails.all()[:50]
    
    context = {
        'campagne': campagne,
        'emails': emails,
    }
    return render(request, 'marketing/campagne_detail.html', context)


@login_required
def campagne_create(request):
    if request.method == 'POST':
        form = CampagneForm(request.POST)
        if form.is_valid():
            campagne = form.save(commit=False)
            campagne.cree_par = request.user
            campagne.save()
            form.save_m2m()
            messages.success(request, f'Campagne "{campagne.nom}" créée avec succès.')
            return redirect('marketing:campagne_detail', pk=campagne.pk)
    else:
        form = CampagneForm()
    return render(request, 'marketing/campagne_form.html', {'form': form, 'titre': 'Nouvelle Campagne'})
    """Créer une nouvelle campagne"""
    if request.method == 'POST':
        form = CampagneForm(request.POST)
        if form.is_valid():
            campagne = form.save()
            messages.success(request, f'Campagne {campagne.nom} créée avec succès')
            return redirect('campagne_detail', pk=campagne.pk)
    else:
        form = CampagneForm()
    
    return render(request, 'marketing/campagne_form.html', {'form': form, 'action': 'Créer'})


@login_required
def campagne_edit(request, pk):
    campagne = get_object_or_404(Campagne, pk=pk)
    """Modifier une campagne"""
    campagne = get_object_or_404(Campagne, pk=pk)
    
    if request.method == 'POST':
        form = CampagneForm(request.POST, instance=campagne)
        if form.is_valid():
            form.save()
            messages.success(request, f'Campagne "{campagne.nom}" mise à jour.')
            return redirect('marketing:campagne_detail', pk=campagne.pk)
    else:
        form = CampagneForm(instance=campagne)
    return render(request, 'marketing/campagne_form.html', {'form': form, 'campagne': campagne, 'titre': 'Modifier la Campagne'})


@login_required
def campagne_delete(request, pk):
    campagne = get_object_or_404(Campagne, pk=pk)
    if request.method == 'POST':
        nom = campagne.nom
        campagne.delete()
        messages.success(request, f'Campagne "{nom}" supprimée.')
        return redirect('marketing:campagne_list')
    return render(request, 'marketing/campagne_confirm_delete.html', {'campagne': campagne})


# ─────────────────────────────────────────────
# SEGMENTS
# ─────────────────────────────────────────────

@login_required
def segment_list(request):
    segments = Segment.objects.annotate(nb_contacts=Count('contacts'))
    return render(request, 'marketing/segment_list.html', {'segments': segments})


@login_required
def segment_detail(request, pk):
    segment = get_object_or_404(Segment, pk=pk)
    contacts = segment.contacts.all()
    return render(request, 'marketing/segment_detail.html', {'segment': segment, 'contacts': contacts})


@login_required
def segment_create(request):
    if request.method == 'POST':
        form = SegmentForm(request.POST)
        if form.is_valid():
            segment = form.save(commit=False)
            segment.cree_par = request.user
            segment.save()
            messages.success(request, f'Segment "{segment.nom}" créé avec succès.')
            return redirect('marketing:segment_list')
    else:
        form = SegmentForm()
    return render(request, 'marketing/segment_form.html', {'form': form, 'titre': 'Nouveau Segment'})


@login_required
def segment_edit(request, pk):
    segment = get_object_or_404(Segment, pk=pk)
    if request.method == 'POST':
        form = SegmentForm(request.POST, instance=segment)
        if form.is_valid():
            form.save()
            messages.success(request, f'Segment "{segment.nom}" mis à jour.')
            return redirect('marketing:segment_list')
    else:
        form = SegmentForm(instance=segment)
    return render(request, 'marketing/segment_form.html', {'form': form, 'segment': segment, 'titre': 'Modifier le Segment'})


@login_required
def segment_delete(request, pk):
    segment = get_object_or_404(Segment, pk=pk)
    if request.method == 'POST':
        nom = segment.nom
        segment.delete()
        messages.success(request, f'Segment "{nom}" supprimé.')
        return redirect('marketing:segment_list')
    return render(request, 'marketing/segment_confirm_delete.html', {'segment': segment})


# ─────────────────────────────────────────────
# CONTACTS
# ─────────────────────────────────────────────

@login_required
def contact_list(request):
    contacts = Contact.objects.all()
    statut_filter = request.GET.get('statut', '')
    search = request.GET.get('q', '')
    segment_filter = request.GET.get('segment', '')

    if statut_filter:
        contacts = contacts.filter(statut=statut_filter)
    if search:
        contacts = contacts.filter(
            Q(prenom__icontains=search) | Q(nom__icontains=search) |
            Q(email__icontains=search) | Q(entreprise__icontains=search)
        )
    if segment_filter:
        contacts = contacts.filter(segments__id=segment_filter)

    segments = Segment.objects.all()
    context = {
        'contacts': contacts,
        'statut_filter': statut_filter,
        'search': search,
        'segment_filter': segment_filter,
        'segments': segments,
        'statut_choices': Contact.STATUT_CHOICES,
    }
    return render(request, 'marketing/contact_list.html', context)


@login_required
def contact_detail(request, pk):
    contact = get_object_or_404(Contact, pk=pk)
    emails_recus = contact.emails_recus.all()[:10]
    return render(request, 'marketing/contact_detail.html', {'contact': contact, 'emails_recus': emails_recus})


@login_required
def contact_create(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            contact = form.save()
            messages.success(request, f'Contact "{contact.nom_complet()}" créé avec succès.')
            return redirect('marketing:contact_list')
    else:
        form = ContactForm()
    return render(request, 'marketing/contact_form.html', {'form': form, 'titre': 'Nouveau Contact'})


@login_required
def contact_edit(request, pk):
    contact = get_object_or_404(Contact, pk=pk)
    if request.method == 'POST':
        form = ContactForm(request.POST, instance=contact)
        if form.is_valid():
            form.save()
            messages.success(request, 'Contact mis à jour.')
            return redirect('marketing:contact_detail', pk=contact.pk)
    else:
        form = ContactForm(instance=contact)
    return render(request, 'marketing/contact_form.html', {'form': form, 'contact': contact, 'titre': 'Modifier le Contact'})


@login_required
def contact_delete(request, pk):
    contact = get_object_or_404(Contact, pk=pk)
    if request.method == 'POST':
        nom = contact.nom_complet()
        contact.delete()
        messages.success(request, f'Contact "{nom}" supprimé.')
        return redirect('marketing:contact_list')
    return render(request, 'marketing/contact_confirm_delete.html', {'contact': contact})


# ─────────────────────────────────────────────
# NEWSLETTERS
# ─────────────────────────────────────────────

@login_required
def newsletter_list(request):
    newsletters = Newsletter.objects.all()
    return render(request, 'marketing/newsletter_list.html', {'newsletters': newsletters})


@login_required
def newsletter_detail(request, pk):
    newsletter = get_object_or_404(Newsletter, pk=pk)
    envois = newsletter.emails.all()[:20]
    return render(request, 'marketing/newsletter_detail.html', {'newsletter': newsletter, 'envois': envois})


@login_required
def newsletter_create(request):
    if request.method == 'POST':
        form = NewsletterForm(request.POST)
        if form.is_valid():
            newsletter = form.save(commit=False)
            newsletter.cree_par = request.user
            newsletter.save()
            messages.success(request, 'Newsletter créée avec succès.')
            return redirect('marketing:newsletter_detail', pk=newsletter.pk)
    else:
        form = NewsletterForm()
    return render(request, 'marketing/newsletter_form.html', {'form': form, 'titre': 'Nouvelle Newsletter'})


@login_required
def newsletter_edit(request, pk):
    newsletter = get_object_or_404(Newsletter, pk=pk)
    if request.method == 'POST':
        form = NewsletterForm(request.POST, instance=newsletter)
        if form.is_valid():
            form.save()
            messages.success(request, 'Newsletter mise à jour.')
            return redirect('marketing:newsletter_detail', pk=newsletter.pk)
    else:
        form = NewsletterForm(instance=newsletter)
    return render(request, 'marketing/newsletter_form.html', {'form': form, 'newsletter': newsletter, 'titre': 'Modifier la Newsletter'})


@login_required
def newsletter_delete(request, pk):
    newsletter = get_object_or_404(Newsletter, pk=pk)
    if request.method == 'POST':
        newsletter.delete()
        messages.success(request, 'Newsletter supprimée.')
        return redirect('marketing:newsletter_list')
    return render(request, 'marketing/newsletter_confirm_delete.html', {'newsletter': newsletter})


# ─────────────────────────────────────────────
# LEADS
# ─────────────────────────────────────────────

@login_required
def lead_list(request):
    leads = Lead.objects.all()
    statut_filter = request.GET.get('statut', '')
    source_filter = request.GET.get('source', '')
    search = request.GET.get('q', '')

    if statut_filter:
        leads = leads.filter(statut=statut_filter)
    if source_filter:
        leads = leads.filter(source=source_filter)
    if search:
        leads = leads.filter(
            Q(prenom__icontains=search) | Q(nom__icontains=search) |
            Q(email__icontains=search) | Q(entreprise__icontains=search)
        )

    context = {
        'leads': leads,
        'statut_filter': statut_filter,
        'source_filter': source_filter,
        'search': search,
        'statut_choices': Lead.STATUT_CHOICES,
        'source_choices': Lead.SOURCE_CHOICES,
    }
    return render(request, 'marketing/lead_list.html', context)


@login_required
def lead_detail(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    return render(request, 'marketing/lead_detail.html', {'lead': lead})


@login_required
def lead_create(request):
    if request.method == 'POST':
        form = LeadForm(request.POST)
        if form.is_valid():
            lead = form.save()
            messages.success(request, f'Lead "{lead.nom_complet()}" créé avec succès.')
            return redirect('marketing:lead_detail', pk=lead.pk)
    else:
        form = LeadForm()
    return render(request, 'marketing/lead_form.html', {'form': form, 'titre': 'Nouveau Lead'})


@login_required
def lead_edit(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    if request.method == 'POST':
        form = LeadForm(request.POST, instance=lead)
        if form.is_valid():
            form.save()
            messages.success(request, 'Lead mis à jour.')
            return redirect('marketing:lead_detail', pk=lead.pk)
    else:
        form = LeadForm(instance=lead)
    return render(request, 'marketing/lead_form.html', {'form': form, 'lead': lead, 'titre': 'Modifier le Lead'})


@login_required
def lead_delete(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    if request.method == 'POST':
        nom = lead.nom_complet()
        lead.delete()
        messages.success(request, f'Lead "{nom}" supprimé.')
        return redirect('marketing:lead_list')
    return render(request, 'marketing/lead_confirm_delete.html', {'lead': lead})


@login_required
def lead_convertir(request, pk):
    """Convertir un lead en contact"""
    lead = get_object_or_404(Lead, pk=pk)
    if request.method == 'POST':
        contact, created = Contact.objects.get_or_create(
            email=lead.email,
            defaults={
                'prenom': lead.prenom,
                'nom': lead.nom,
                'telephone': lead.telephone,
                'entreprise': lead.entreprise,
                'poste': lead.poste,
                'source': lead.get_source_display(),
            }
        )
        lead.statut = 'converti'
        lead.converti_en_contact = contact
        lead.save()
        if created:
            messages.success(request, f'Lead converti en contact : {contact.nom_complet()}')
        else:
            messages.info(request, f'Contact existant mis à jour : {contact.nom_complet()}')
        return redirect('marketing:contact_detail', pk=contact.pk)
    return render(request, 'marketing/lead_convertir.html', {'lead': lead})


# ─────────────────────────────────────────────
# FORMULAIRES LEADS (PUBLIC)
# ─────────────────────────────────────────────

def formulaire_public(request, pk):
    """Vue publique du formulaire de capture de lead"""
    formulaire = get_object_or_404(FormulaireLead, pk=pk, actif=True)
    succes = False
    if request.method == 'POST':
        form = LeadPublicForm(request.POST)
        if form.is_valid():
            lead = Lead.objects.create(
                prenom=form.cleaned_data['prenom'],
                nom=form.cleaned_data['nom'],
                email=form.cleaned_data['email'],
                telephone=form.cleaned_data.get('telephone', ''),
                entreprise=form.cleaned_data.get('entreprise', ''),
                message=form.cleaned_data.get('message', ''),
                source='formulaire_web',
                campagne=formulaire.campagne,
            )
            formulaire.nombre_soumissions += 1
            formulaire.save()
            succes = True
    else:
        form = LeadPublicForm()
    return render(request, 'marketing/formulaire_public.html', {
        'formulaire': formulaire,
        'form': form,
        'succes': succes,
    })


@login_required
def formulaire_list(request):
    formulaires = FormulaireLead.objects.all()
    return render(request, 'marketing/formulaire_list.html', {'formulaires': formulaires})


@login_required
def formulaire_create(request):
    if request.method == 'POST':
        form = FormulaireLeadForm(request.POST)
        if form.is_valid():
            formulaire = form.save(commit=False)
            formulaire.cree_par = request.user
            formulaire.save()
            messages.success(request, 'Formulaire créé avec succès.')
            return redirect('marketing:formulaire_list')
    else:
        form = FormulaireLeadForm()
    return render(request, 'marketing/formulaire_form.html', {'form': form, 'titre': 'Nouveau Formulaire'})
            messages.success(request, 'Campagne mise à jour avec succès')
            return redirect('campagne_detail', pk=campagne.pk)
    else:
        form = CampagneForm(instance=campagne)
    
    return render(request, 'marketing/campagne_form.html', {'form': form, 'action': 'Modifier', 'campagne': campagne})


@login_required
def email_list(request):
    """Liste des emails envoyés"""
    emails = EmailEnvoye.objects.select_related('client', 'campagne')
    
    # Filtres
    statut = request.GET.get('statut', '')
    campagne_id = request.GET.get('campagne', '')
    
    if statut:
        emails = emails.filter(statut=statut)
    
    if campagne_id:
        emails = emails.filter(campagne_id=campagne_id)
    
    # Pagination
    paginator = Paginator(emails, 30)
    page = request.GET.get('page', 1)
    emails_page = paginator.get_page(page)
    
    # Statistiques
    stats = {
        'total': EmailEnvoye.objects.count(),
        'envoyes': EmailEnvoye.objects.filter(statut='envoye').count(),
        'ouverts': EmailEnvoye.objects.filter(statut='ouvert').count(),
        'cliques': EmailEnvoye.objects.filter(statut='clique').count(),
        'erreurs': EmailEnvoye.objects.filter(statut='erreur').count(),
    }
    
    context = {
        'emails': emails_page,
        'stats': stats,
        'statut': statut,
        'campagnes': Campagne.objects.all(),
    }
    return render(request, 'marketing/email_list.html', context)


@login_required
def sequence_list(request):
    """Liste des séquences d'emails"""
    sequences = SequenceEmail.objects.prefetch_related('emails')
    
    context = {
        'sequences': sequences,
    }
    return render(request, 'marketing/sequence_list.html', context)


@login_required
def sequence_detail(request, pk):
    """Détail d'une séquence"""
    sequence = get_object_or_404(SequenceEmail, pk=pk)
    emails = sequence.emails.all()
    
    context = {
        'sequence': sequence,
        'emails': emails,
    }
    return render(request, 'marketing/sequence_detail.html', context)
