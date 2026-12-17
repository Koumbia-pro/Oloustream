"""Catalogue des décors 2027 : prix, pages publiques, fusion des fiches, import des décors."""
import io
import itertools
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.forms.models import model_to_dict
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from PIL import Image

from apps.core.tests.factories import make_staff, make_studio
from apps.studio import pricing
from apps.studio.choices import CatalogueBlockChoices, EquipmentStatus
from apps.studio.forms import StudioForm
from apps.studio.models import Equipment, Studio, StudioPhoto

NODE = shutil.which("node")
TARIFS_JS = Path(settings.BASE_DIR) / "static" / "js" / "tarifs.js"


def image_bytes(fmt="PNG", size=(60, 40)):
    buffer = io.BytesIO()
    Image.new("RGB", size, (180, 60, 40)).save(buffer, fmt)
    return buffer.getvalue()


def upload(name="photo.png"):
    return SimpleUploadedFile(name, image_bytes(), content_type="image/png")


class MediaMixin:
    """Fichiers envoyés pendant les tests : dossier temporaire, effacé à la fin."""

    def setUp(self):
        super().setUp()
        self.media = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.media, ignore_errors=True)
        override = override_settings(MEDIA_ROOT=self.media)
        override.enable()
        self.addCleanup(override.disable)


# ---------- Prix ----------
class PricingTests(SimpleTestCase):
    def test_exemples_du_catalogue(self):
        cases = [
            (dict(formula="espace", tariff="createur", duration="1h"), 20_000),
            (dict(formula="allinone", tariff="entrepreneur", video="3", makeup=True), 110_000),
            (dict(formula="tournage", tariff="entrepreneur", duration="2h", cameras=2), 110_000),
            (dict(formula="allinone", tariff="entreprise", video="55", people=4), 470_000),
            (dict(formula="tournage", tariff="partenaire", duration="4h", cameras=3), 256_000),
        ]
        self.assertEqual([total for _, total in cases], [example[2] for example in pricing.EXAMPLES])
        for options, total in cases:
            with self.subTest(**options):
                options = dict(options)
                self.assertEqual(pricing.estimate(options.pop("formula"), options.pop("tariff"), **options)["total"], total)

    def test_dimanche_deux_heures_minimum_et_majoration(self):
        result = pricing.estimate("espace", "createur", duration="1h", surcharge=True)
        two_hours = pricing.ESPACE_PRICES["2h"][0]
        self.assertEqual(result["lines"][0][1], two_hours)
        self.assertEqual(result["total"], two_hours + two_hours * 25 // 100)

    def test_au_dela_de_cinq_personnes_sur_devis(self):
        self.assertTrue(pricing.estimate("espace", "createur", people=6)["on_quote"])

    def test_express_seulement_pour_all_in_one(self):
        self.assertEqual(pricing.estimate("tournage", "createur", express=True)["total"],
                         pricing.TOURNAGE_PRICES[1]["1h"][0])

    def test_prix_d_appel(self):
        self.assertEqual(pricing.starting_prices(), {"espace": 20_000, "tournage": 35_000, "allinone": 65_000})


class PricingParityTests(SimpleTestCase):
    """Le calculateur de la page (tarifs.js) et pricing.estimate() donnent les mêmes totaux."""

    def setUp(self):
        if not NODE:
            self.skipTest("Node.js absent : comparaison avec tarifs.js ignorée.")

    def cases(self):
        options = itertools.product(range(1, 7), (False, True), (False, True))
        for (people, makeup, surcharge), tariff in itertools.product(options, pricing.TARIFF_INDEX):
            for duration in pricing.ESPACE_PRICES:
                yield dict(formula="espace", tariff=tariff, duration=duration, cameras=1, video="3",
                           people=people, makeup=makeup, surcharge=surcharge, express=False)
                for cameras in pricing.TOURNAGE_PRICES:
                    yield dict(formula="tournage", tariff=tariff, duration=duration, cameras=cameras, video="3",
                               people=people, makeup=makeup, surcharge=surcharge, express=False)
            for row in pricing.ALL_IN_ONE:
                yield dict(formula="allinone", tariff=tariff, duration="1h", cameras=1, video=row["code"],
                           people=people, makeup=makeup, surcharge=surcharge, express=surcharge)

    def test_memes_totaux_que_python(self):
        cases = list(self.cases())
        script = (
            "require(process.argv[1]);"
            "const input = JSON.parse(require('fs').readFileSync(0, 'utf8'));"
            "const out = input.cases.map(c => { const r = globalThis.OloustreamPricing.estimate(input.data, c);"
            " return r.onQuote ? null : r.total; });"
            "process.stdout.write(JSON.stringify(out));"
        )
        payload = json.dumps({"data": pricing.calculator_data(), "cases": cases})
        result = subprocess.run([NODE, "-e", script, str(TARIFS_JS)], input=payload, capture_output=True,
                                text=True, timeout=30, check=True)
        js_totals = json.loads(result.stdout)
        self.assertEqual(len(js_totals), len(cases))
        for case, js_total in zip(cases, js_totals):
            options = dict(case)
            expected = pricing.estimate(options.pop("formula"), options.pop("tariff"), **options)["total"]
            self.assertEqual(js_total, expected, case)


# ---------- Pages publiques ----------
class StudioListTests(TestCase):
    def setUp(self):
        self.on_site = make_studio("Duo Terracotta")
        self.custom = Studio.objects.create(name="Plateau Wadjo", catalogue_block=CatalogueBlockChoices.CUSTOM)
        self.hidden = Studio.objects.create(name="Décor caché", is_active=False)
        self.duplicate = Studio.objects.create(name="Doublon Terracotta", merged_into=self.on_site)

    def test_deux_blocs_et_fiches_publiques_seulement(self):
        response = self.client.get(reverse("studio:user_studio_list"))
        self.assertEqual(list(response.context["on_site_studios"]), [self.on_site])
        self.assertEqual(list(response.context["custom_studios"]), [self.custom])
        self.assertContains(response, "Sur place, prêts à tourner")
        self.assertContains(response, "Décors sur mesure, sur devis")
        self.assertNotContains(response, "Décor caché")
        self.assertNotContains(response, "Doublon Terracotta")

    def test_lien_whatsapp_par_decor(self):
        response = self.client.get(reverse("studio:user_studio_list"))
        self.assertContains(response, self.on_site.whatsapp_url)
        self.assertContains(response, self.custom.whatsapp_url)
        self.assertIn("Je souhaite réserver le décor « Duo Terracotta »", self.on_site.whatsapp_message)
        self.assertIn("Pouvez-vous me faire un devis ?", self.custom.whatsapp_message)


class StudioDetailTests(TestCase):
    def setUp(self):
        self.target = make_studio("Duo Rotin")

    def url(self, studio):
        return reverse("studio:user_studio_detail", args=[studio.pk])

    def test_fiche_fusionnee_redirige_definitivement(self):
        duplicate = Studio.objects.create(name="Studio Rotin bis", merged_into=self.target)
        response = self.client.get(self.url(duplicate))
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response["Location"], self.url(self.target))

    def test_fiche_fusionnee_dans_un_decor_masque_introuvable(self):
        self.target.is_active = False
        self.target.save()
        duplicate = Studio.objects.create(name="Studio Rotin bis", merged_into=self.target)
        self.assertEqual(self.client.get(self.url(duplicate)).status_code, 404)

    def test_fiche_masquee_introuvable(self):
        hidden = Studio.objects.create(name="Décor caché", is_active=False)
        self.assertEqual(self.client.get(self.url(hidden)).status_code, 404)

    def test_bouton_whatsapp_du_decor(self):
        response = self.client.get(self.url(self.target))
        self.assertContains(response, "Réserver ce décor sur WhatsApp")
        self.assertContains(response, self.target.whatsapp_url)


class AlbumTests(MediaMixin, TestCase):
    def test_album_decors_sur_place_et_photos_choisies(self):
        on_site = make_studio("Duo Rose")
        StudioPhoto.objects.create(studio=on_site, image=upload(), caption="Vue de face")
        StudioPhoto.objects.create(studio=on_site, image=upload(), caption="Réservée aux réseaux", in_album=False)
        custom = Studio.objects.create(name="Plateau Débat", catalogue_block=CatalogueBlockChoices.CUSTOM)
        StudioPhoto.objects.create(studio=custom, image=upload(), caption="Inspiration sur devis")

        response = self.client.get(reverse("studio:album"))
        self.assertContains(response, "Vue de face")
        self.assertNotContains(response, "Réservée aux réseaux")
        self.assertNotContains(response, "Inspiration sur devis")

    def test_photos_converties_en_webp(self):
        photo = StudioPhoto.objects.create(studio=make_studio(), image=upload())
        self.assertTrue(photo.image.name.endswith(".webp"))


class PricingPageTests(TestCase):
    def test_page_tarifs_et_donnees_du_calculateur(self):
        response = self.client.get(reverse("studio:pricing"))
        self.assertContains(response, 'id="pricing-calc"')
        match = re.search(r'<script id="pricing-data" type="application/json">(.*?)</script>',
                          response.content.decode(), re.S)
        self.assertEqual(json.loads(match.group(1)), json.loads(json.dumps(pricing.calculator_data())))

    def test_tarifs_et_album_dans_le_plan_du_site(self):
        response = self.client.get(reverse("core:sitemap"))
        self.assertContains(response, reverse("studio:pricing"))
        self.assertContains(response, reverse("studio:album"))


class SiteContentTests(TestCase):
    def test_location_de_materiel_masquee_sans_materiel(self):
        link = reverse("studio:user_equipment_list")
        without = self.client.get(reverse("core:home")).content.decode().count(link)
        Equipment.objects.create(name="Caméra 4K", is_available_for_rent=True, status=EquipmentStatus.AVAILABLE)
        with_equipment = self.client.get(reverse("core:home")).content.decode().count(link)
        self.assertGreater(with_equipment, without)

    def test_offres_affichent_les_packs_du_studio(self):
        response = self.client.get(reverse("services_app:user_offers_list"))
        self.assertContains(response, 'id="packs-studio"')
        self.assertContains(response, pricing.PACKS[0]["name"])

    def test_partage_sur_x_sans_titre_vide(self):
        response = self.client.get(reverse("studio:pricing"))
        self.assertNotContains(response, 'content=""')
        self.assertContains(response, '<meta name="twitter:card" content="summary_large_image">', html=False)

    def test_a_propos_chiffres_de_la_plaquette(self):
        response = self.client.get(reverse("core:about"))
        self.assertContains(response, 'data-counter="796"')
        self.assertNotContains(response, "836")


# ---------- Tableau de bord ----------
def studio_form_data(studio, **changes):
    fields = [name for name in StudioForm.Meta.fields if name != "image"]
    data = model_to_dict(studio, fields=fields)
    data["usage_tags"] = studio.usage_tag_list
    data.update(changes)
    post = {"photos-TOTAL_FORMS": "0", "photos-INITIAL_FORMS": "0",
            "photos-MIN_NUM_FORMS": "0", "photos-MAX_NUM_FORMS": "1000"}
    for key, value in data.items():
        if value is None:
            post[key] = ""
        elif value is True:
            post[key] = "on"
        elif value is not False:
            post[key] = value
    return post


class DashboardStudioTests(MediaMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.client.force_login(make_staff())

    def test_fusion_deplace_les_photos_et_redirige(self):
        target = Studio.objects.create(name="Duo Rotin", image=upload("rotin.png"))
        source = Studio.objects.create(name="Studio Rotin bis", image=upload("bis.png"))
        StudioPhoto.objects.create(studio=source, image=upload("bis-2.png"), caption="Autre angle")
        older = Studio.objects.create(name="Ancien doublon", merged_into=source)

        data = studio_form_data(source, merged_into=target.pk, usage_tags=["DUO", "PODCAST"])
        response = self.client.post(reverse("dashboard:studios_edit", args=[source.pk]), data, follow=True)

        self.assertContains(response, "est fusionnée dans « Duo Rotin »")
        source.refresh_from_db()
        older.refresh_from_db()
        self.assertEqual(source.merged_into, target)
        self.assertEqual(older.merged_into, target)
        self.assertEqual(source.usage_tags, "DUO PODCAST")
        self.assertEqual(target.photos.count(), 2)
        self.assertEqual(source.photos.count(), 0)
        self.assertEqual(self.client.get(reverse("studio:user_studio_detail", args=[source.pk])).status_code, 301)

    def test_creation_avec_photo_de_galerie(self):
        studio = Studio(name="Fauteuil Solo")
        data = studio_form_data(studio, usage_tags=["SOLO"])
        data.update({
            "photos-TOTAL_FORMS": "1",
            "photos-0-image": upload("solo.png"),
            "photos-0-caption": "Cadré pour le mobile",
            "photos-0-position": "1",
            "photos-0-in_album": "on",
        })
        response = self.client.post(reverse("dashboard:studios_create"), data)
        created = Studio.objects.get(name="Fauteuil Solo")
        self.assertRedirects(response, reverse("dashboard:studios_detail", args=[created.pk]))
        photo = created.photos.get()
        self.assertEqual(photo.caption, "Cadré pour le mobile")
        self.assertTrue(photo.image.name.endswith(".webp"))


# ---------- Import des 7 décors ----------
class LoadDecorsCommandTests(MediaMixin, TestCase):
    def run_command(self, *args):
        out = io.StringIO()
        call_command("load_decors_2027", *args, stdout=out)
        return out.getvalue()

    def test_cree_les_sept_decors_masques_puis_publie(self):
        output = self.run_command()
        decors = Studio.objects.order_by("position")
        self.assertEqual(decors.count(), 7)
        self.assertFalse(decors.filter(is_active=True).exists())
        self.assertEqual(set(decors.values_list("catalogue_block", flat=True)), {CatalogueBlockChoices.ON_SITE})
        self.assertIn("--publish", output)

        output = self.run_command("--publish")
        self.assertEqual(Studio.objects.count(), 7)
        self.assertEqual(Studio.objects.public().count(), 7)
        self.assertNotIn("--publish", output)

    def test_complete_sans_ecraser_une_fiche_existante(self):
        existing = Studio.objects.create(name="duo rotin", description="Texte maison", is_active=True)
        self.run_command()
        existing.refresh_from_db()
        self.assertEqual(existing.description, "Texte maison")
        self.assertTrue(existing.tagline)
        self.assertTrue(existing.is_active)
        self.assertEqual(Studio.objects.count(), 7)

    def test_simulation_n_enregistre_rien(self):
        self.run_command("--dry-run")
        self.assertFalse(Studio.objects.exists())

    def test_photos_importees_une_seule_fois(self):
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        for stem in ("01-duo-terracotta-face", "01-duo-terracotta-lumiere-violette"):
            (folder / f"{stem}.jpg").write_bytes(image_bytes("JPEG"))

        self.run_command("--photos", str(folder))
        decor = Studio.objects.get(name="Duo Terracotta")
        self.assertTrue(decor.image.name.endswith(".webp"))
        self.assertEqual(decor.photos.count(), 1)

        self.run_command("--photos", str(folder))
        self.assertEqual(decor.photos.count(), 1)
