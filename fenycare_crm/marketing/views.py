from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import EmailMultiAlternatives
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import CampagneForm, CampagneSendForm, EmailSequenceForm, SequenceEmailForm
from .models import Campagne, EmailEnvoye, SequenceEmail


@login_required
def marketing_dashboard(request):
    campagnes = Campagne.objects.all()
    emails = EmailEnvoye.objects.all()
    sequences = SequenceEmail.objects.all()
    return render(request, "marketing/dashboard.html", {
        "stats": {
            "campagnes_total": campagnes.count(),
            "campagnes_actives": campagnes.filter(statut="active").count(),
            "campagnes_planifiees": campagnes.filter(statut="planifiee").count(),
            "emails_envoyes": emails.count(),
            "emails_ouverts": emails.filter(statut__in=["ouvert", "clique"]).count(),
            "sequences_actives": sequences.filter(actif=True).count(),
        }
    })


@login_required
def campagne_list(request):
    campagnes = Campagne.objects.all()
    search = request.GET.get("search", "").strip()
    statut = request.GET.get("statut", "").strip()
    if search:
        campagnes = campagnes.filter(Q(nom__icontains=search) | Q(sujet__icontains=search) | Q(segment__icontains=search))
    if statut:
        campagnes = campagnes.filter(statut=statut)
    campagnes = Paginator(campagnes, 12).get_page(request.GET.get("page", 1))
    return render(request, "marketing/campagne_list.html", {"campagnes": campagnes})


@login_required
def campagne_detail(request, pk):
    campagne = get_object_or_404(Campagne, pk=pk)
    emails = campagne.emails.select_related("client").all()[:100]
    return render(request, "marketing/campagne_detail.html", {"campagne": campagne, "emails": emails})


@login_required
def campagne_create(request):
    form = CampagneForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        campagne = form.save()
        messages.success(request, f'Campagne "{campagne.nom}" créée avec succès.')
        return redirect("campagne_detail", pk=campagne.pk)
    return render(request, "marketing/campagne_form.html", {"form": form, "action": "Créer"})


@login_required
def campagne_edit(request, pk):
    campagne = get_object_or_404(Campagne, pk=pk)
    form = CampagneForm(request.POST or None, instance=campagne)
    if request.method == "POST" and form.is_valid():
        campagne = form.save()
        messages.success(request, f'Campagne "{campagne.nom}" mise à jour.')
        return redirect("campagne_detail", pk=campagne.pk)
    return render(request, "marketing/campagne_form.html", {"form": form, "action": "Modifier", "campagne": campagne})


@login_required
def campagne_delete(request, pk):
    campagne = get_object_or_404(Campagne, pk=pk)
    if request.method == "POST":
        nom = campagne.nom
        campagne.delete()
        messages.success(request, f'Campagne "{nom}" supprimée.')
        return redirect("campagne_list")
    return render(request, "marketing/campagne_delete.html", {"campagne": campagne})


@login_required
def campagne_duplicate(request, pk):
    campagne = get_object_or_404(Campagne, pk=pk)
    copie = Campagne.objects.create(
        nom=f"{campagne.nom} - Copie",
        type_campagne=campagne.type_campagne,
        statut="brouillon",
        description=campagne.description,
        segment=campagne.segment,
        sujet=campagne.sujet,
        contenu_html=campagne.contenu_html,
        contenu_texte=campagne.contenu_texte,
    )
    messages.success(request, f'Campagne dupliquée : "{copie.nom}".')
    return redirect("campagne_edit", pk=copie.pk)


@login_required
def campagne_send(request, pk):
    campagne = get_object_or_404(Campagne, pk=pk)
    form = CampagneSendForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        audience = list(campagne.audience_queryset())

        print("=== AUDIENCE CAMPAGNE ===")
        print("Nombre de clients :", len(audience))
        for client in audience:
            print(f"ID={client.id} | nom={client} | email=[{client.email}]")

        if not audience:
            messages.warning(request, "Aucun client ne correspond à ce segment.")
            return redirect("campagne_detail", pk=campagne.pk)

        sent_count = 0
        error_count = 0
        for client in audience:
            email_log = EmailEnvoye.objects.create(
                campagne=campagne,
                client=client,
                type_email="marketing",
                statut="en_attente",
                sujet=campagne.sujet,
                contenu=campagne.contenu_texte or campagne.contenu_html
            )

            try:
                message = EmailMultiAlternatives(
                    subject=campagne.sujet,
                    body=campagne.contenu_texte or campagne.contenu_html,
                    to=[client.email]
                )

                if campagne.contenu_html:
                    message.attach_alternative(campagne.contenu_html, "text/html")

                message.send(fail_silently=False)

                email_log.statut = "envoye"
                email_log.erreur = ""
                email_log.save(update_fields=["statut", "erreur"])

                sent_count += 1

            except Exception as exc:
                print("ERREUR SMTP :", repr(exc))

                email_log.statut = "erreur"
                email_log.erreur = str(exc)
                email_log.save(update_fields=["statut", "erreur"])

                error_count += 1

        campagne.statut = "terminee" if sent_count else campagne.statut
        campagne.date_envoi = campagne.date_envoi or timezone.now()
        campagne.save(update_fields=["statut", "date_envoi", "updated_at"])
        campagne.refresh_stats()
        messages.success(request, f'Envoi terminé : {sent_count} email(s) envoyés, {error_count} erreur(s).')
        return redirect("campagne_detail", pk=campagne.pk)
    return render(request, "marketing/campagne_send.html", {"campagne": campagne, "form": form, "audience_count": campagne.audience_queryset().count()})


@login_required
def email_list(request):
    emails = EmailEnvoye.objects.select_related("client", "campagne").all()
    return render(request, "marketing/email_list.html", {"emails": Paginator(emails, 25).get_page(request.GET.get("page", 1))})


@login_required
def sequence_list(request):
    sequences = SequenceEmail.objects.prefetch_related("emails").annotate(nb=Count("emails"))
    return render(request, "marketing/sequence_list.html", {"sequences": sequences})


@login_required
def sequence_detail(request, pk):
    sequence = get_object_or_404(SequenceEmail.objects.prefetch_related("emails"), pk=pk)
    email_form = EmailSequenceForm(request.POST or None)
    if request.method == "POST" and email_form.is_valid():
        step = email_form.save(commit=False)
        step.sequence = sequence
        step.save()
        messages.success(request, "Étape ajoutée à la séquence.")
        return redirect("sequence_detail", pk=sequence.pk)
    return render(request, "marketing/sequence_detail.html", {"sequence": sequence, "emails": sequence.emails.all(), "email_form": email_form})


@login_required
def sequence_create(request):
    form = SequenceEmailForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        sequence = form.save()
        messages.success(request, f'Séquence "{sequence.nom}" créée.')
        return redirect("sequence_detail", pk=sequence.pk)
    return render(request, "marketing/sequence_form.html", {"form": form, "action": "Créer"})


@login_required
def sequence_edit(request, pk):
    sequence = get_object_or_404(SequenceEmail, pk=pk)
    form = SequenceEmailForm(request.POST or None, instance=sequence)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f'Séquence "{sequence.nom}" mise à jour.')
        return redirect("sequence_detail", pk=sequence.pk)
    return render(request, "marketing/sequence_form.html", {"form": form, "action": "Modifier", "sequence": sequence})
