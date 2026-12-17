# apps/studio/views.py
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Prefetch
from django.http import Http404
from django.shortcuts import render, redirect, get_object_or_404

from .forms import (
    ReservationCreateForm,
    EquipmentReservationForm,
    ProjectReservationForm,
)
from . import pricing
from .models import Reservation, Equipment, Studio, StudioPhoto
from .choices import CatalogueBlockChoices, ReservationStatus, EquipmentStatus, StudioUsageChoices
from .services import log_reservation_status_change
from apps.notifications.services import notify_admins_new_reservation
from apps.notifications.emailing import send_reservation_received_email
from apps.core.utils import send_safely


# ---------- RÉSERVATIONS UTILISATEUR ----------

@login_required
def user_reservation_list_view(request):
    reservations = (
        Reservation.objects.filter(user=request.user)
        .select_related("studio", "service")
        .prefetch_related("equipments")
        .order_by("-created_at")
    )
    return render(request, "user/reservations/list.html", {"reservations": reservations})


@login_required
def user_reservation_create_view(request):
    if request.method == "POST":
        form = ReservationCreateForm(request.POST)
        if form.is_valid():
            reservation = form.save(commit=False)
            reservation.user = request.user
            reservation.status = ReservationStatus.PENDING
            reservation.save()
            form.save_m2m()

            log_reservation_status_change(
                reservation=reservation,
                old_status=ReservationStatus.PENDING,
                new_status=ReservationStatus.PENDING,
                changed_by=request.user,
                note="Création de la réservation par l'utilisateur.",
                force=True,
            )

            notify_admins_new_reservation(reservation)
            send_safely(send_reservation_received_email, request, reservation)

            messages.success(request, "Votre réservation a été créée et est en attente de validation.")
            return redirect("studio:user_reservations_list")
    else:
        form = ReservationCreateForm()

    return render(request, "user/reservations/create.html", {"form": form})


# ---------- MATÉRIEL ----------

def user_equipment_list_view(request):
    equipments = Equipment.objects.filter(
        is_available_for_rent=True,
        status=EquipmentStatus.AVAILABLE,
    ).select_related("category").order_by("category__name", "name")
    return render(request, "user/equipments/list.html", {"equipments": equipments})


def user_equipment_detail_view(request, pk):
    equipment = get_object_or_404(Equipment.objects.select_related("category"), pk=pk, is_available_for_rent=True)
    return render(request, "user/equipments/detail.html", {"equipment": equipment})


@login_required
def user_equipment_reserve_view(request, pk):
    equipment = get_object_or_404(Equipment, pk=pk)

    if not equipment.is_available_for_rent or equipment.status != EquipmentStatus.AVAILABLE:
        messages.error(request, "Cet équipement n'est pas disponible à la location pour le moment.")
        return redirect("studio:user_equipment_detail", pk=equipment.pk)

    if request.method == "POST":
        form = EquipmentReservationForm(request.POST, equipment=equipment)
        if form.is_valid():
            reservation = form.save(commit=False)
            reservation.user = request.user
            reservation.status = ReservationStatus.PENDING
            reservation.save()
            reservation.equipments.add(equipment)

            log_reservation_status_change(
                reservation=reservation,
                old_status=ReservationStatus.PENDING,
                new_status=ReservationStatus.PENDING,
                changed_by=request.user,
                note=f"Réservation de matériel '{equipment.name}' par l'utilisateur.",
                force=True,
            )

            notify_admins_new_reservation(reservation)
            send_safely(send_reservation_received_email, request, reservation)

            messages.success(request, "Votre demande de réservation a été envoyée et est en attente de validation.")
            return redirect("studio:user_reservations_list")
    else:
        form = EquipmentReservationForm(equipment=equipment)

    return render(request, "user/equipments/reserve.html", {"equipment": equipment, "form": form})


# ---------- STUDIOS ----------

def user_studio_list_view(request):
    studios = list(Studio.objects.public().order_by("position", "name"))
    on_site = [s for s in studios if s.catalogue_block == CatalogueBlockChoices.ON_SITE]
    custom = [s for s in studios if s.catalogue_block == CatalogueBlockChoices.CUSTOM]
    return render(request, "user/studios/list.html", {
        "studios": studios,
        "on_site_studios": on_site,
        "custom_studios": custom,
        "usage_filters": StudioUsageChoices.choices,
        "starting_prices": pricing.starting_prices(),
        "opening": pricing.OPENING,
    })


def user_studio_detail_view(request, pk):
    studio = get_object_or_404(Studio.objects.select_related("merged_into"), pk=pk)
    # Fiche fusionnée dans une autre : son ancienne adresse redirige définitivement.
    target = studio.merged_into
    if target is not None and target.is_active and target.merged_into_id is None:
        return redirect("studio:user_studio_detail", pk=target.pk, permanent=True)
    if not studio.is_active or target is not None:
        raise Http404("Studio introuvable")

    others = (
        Studio.objects.public()
        .filter(catalogue_block=studio.catalogue_block)
        .exclude(pk=studio.pk)
        .order_by("position", "name")[:3]
    )
    return render(request, "user/studios/detail.html", {
        "studio": studio,
        "gallery": studio.gallery(),
        "other_studios": others,
        "starting_prices": pricing.starting_prices(),
        "opening": pricing.OPENING,
        "booking_infos": pricing.BOOKING_INFOS,
    })


def studio_album_view(request):
    """Album photo des décors sur place : un sous-album par décor, dans l'ordre du catalogue."""
    decors = (
        Studio.objects.public()
        .filter(catalogue_block=CatalogueBlockChoices.ON_SITE)
        .prefetch_related(Prefetch("photos", queryset=StudioPhoto.objects.filter(in_album=True)))
        .order_by("position", "name")
    )
    albums = [{"studio": decor, "photos": decor.gallery()} for decor in decors]
    albums = [album for album in albums if album["photos"]]
    return render(request, "user/studios/album.html", {
        "albums": albums,
        "photos_count": sum(len(album["photos"]) for album in albums),
    })


def studio_pricing_view(request):
    """Catalogue et tarifs du studio, avec le calculateur « Trouvez votre prix en trois questions »."""
    espace_rows = [{"label": d["label"], "prices": pricing.ESPACE_PRICES[d["code"]]} for d in pricing.DURATIONS]
    tournage_tables = [
        {"cameras": cameras, "rows": [{"label": d["label"], "prices": table[d["code"]]} for d in pricing.DURATIONS]}
        for cameras, table in pricing.TOURNAGE_PRICES.items()
    ]
    decors = (
        Studio.objects.public()
        .filter(catalogue_block=CatalogueBlockChoices.ON_SITE)
        .order_by("position", "name")
        .values_list("name", flat=True)
    )
    return render(request, "user/studios/pricing.html", {
        "p": pricing,
        "price_columns": [t["name"] for t in pricing.TARIFFS[:3]],
        "espace_rows": espace_rows,
        "tournage_tables": tournage_tables,
        "decor_names": list(decors),
        "calculator": pricing.calculator_data(),
    })


@login_required
def user_studio_reserve_view(request, pk):
    """
    Redirection vers le formulaire projet complet (studio pré-sélectionné).
    """
    studio = get_object_or_404(Studio.objects.public(), pk=pk)
    return redirect("studio:user_studio_project_reservation", studio_pk=studio.pk)


# ---------- FORMULAIRE PROJET (GLOBAL OU STUDIO PRÉ-SÉLECTIONNÉ) ----------

@login_required
def user_project_reservation_create_view(request, studio_pk=None):
    studio = None
    if studio_pk is not None:
        studio = get_object_or_404(Studio.objects.public(), pk=studio_pk)

    if request.method == "POST":
        form = ProjectReservationForm(request.POST, studio=studio)
        if form.is_valid():
            reservation = form.save(commit=False)
            reservation.user = request.user
            reservation.status = ReservationStatus.PENDING
            reservation.save()

            log_reservation_status_change(
                reservation=reservation,
                old_status=ReservationStatus.PENDING,
                new_status=ReservationStatus.PENDING,
                changed_by=request.user,
                note="Création de la réservation via formulaire projet.",
                force=True,
            )

            notify_admins_new_reservation(reservation)
            send_safely(send_reservation_received_email, request, reservation)

            messages.success(
                request,
                "Votre demande a été envoyée et est en attente de validation. "
                "Un conseiller vous contactera si nécessaire.",
            )
            return redirect("studio:user_reservations_list")
    else:
        initial = {}
        if request.user.is_authenticated:
            initial = {
                "contact_full_name": request.user.get_full_name(),
                "contact_email": request.user.email,
                "contact_phone": getattr(request.user, "phone", ""),
            }
        form = ProjectReservationForm(studio=studio, initial=initial)

    return render(request, "user/reservations/project_create.html", {
        "form": form,
        "studio": studio,
        "starting_prices": pricing.starting_prices(),
    })
