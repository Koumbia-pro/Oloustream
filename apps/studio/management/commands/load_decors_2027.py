"""
Crée ou complète les 7 décors du catalogue 2027 avec les textes du guide webmaster (16/12/2026).

    python manage.py load_decors_2027 --dry-run
    python manage.py load_decors_2027 --photos /chemin/vers/01_Site_web
    python manage.py load_decors_2027 --photos /chemin/vers/01_Site_web --publish

- Un décor existant est retrouvé par son nom (sans tenir compte des majuscules). Pour garder
  l'adresse d'une ancienne fiche (par exemple la n° 13 qui devient « Duo Rotin »), renommez-la
  d'abord dans le tableau de bord, puis lancez la commande : elle la complète au lieu d'en créer une.
- Seuls les champs vides sont remplis. --overwrite remplace aussi les textes déjà saisis.
- Les nouveaux décors restent masqués : le bloc « Sur place, prêts à tourner » est une promesse,
  à publier une fois chaque décor et ses photos validés. --publish les rend visibles.
- --photos : dossier des images recadrées fournies (01-duo-terracotta-face.jpg…). L'extension
  n'importe pas. Les photos déjà présentes ne sont pas ajoutées deux fois.
"""
from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.studio.choices import CatalogueBlockChoices, StudioTypeChoices
from apps.studio.models import Studio, StudioPhoto

IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")

# (nom de fichier sans extension, légende, dans l'album). La première photo devient l'image principale.
DECORS = [
    {
        "name": "Duo Terracotta",
        "studio_type": StudioTypeChoices.VIDEO,
        "tagline": "Deux fauteuils terracotta, une lampe en rotin, une lumière chaude : le décor des "
                   "conversations qui prennent leur temps.",
        "description": "Vous êtes deux, vous avez quelque chose à vous dire et vous voulez que l'image soit aussi "
                       "chaleureuse que l'échange. Le Duo Terracotta réunit deux fauteuils enveloppants, une table "
                       "en bois et un fond mêlant tasseaux et motif végétal. La lumière peut rester chaude ou passer "
                       "au violet selon l'ambiance recherchée.",
        "ideal_for": "Podcast vidéo, interview, émission à deux, vœux en duo",
        "visible_items": "2 fauteuils terracotta, table basse en bois, 2 micros sur bras, lampe suspendue, "
                         "2 boîtes à lumière",
        "seating": "2 places",
        "capacity": 2,
        "usage_tags": "DUO PODCAST",
        "image_alt": "Deux fauteuils terracotta et deux micros sur bras devant un mur en tasseaux de bois, "
                     "studio Oloustream à Ouagadougou",
        "meta_description": "Studio vidéo à Ouagadougou pour podcast et interview à deux : fauteuils terracotta, "
                            "micros sur bras et lumière chaude ou violette.",
        "photos": [
            ("01-duo-terracotta-face", "Duo Terracotta, vue de face", True),
            ("01-duo-terracotta-lumiere-violette", "Les mêmes fauteuils, sous lumière violette", True),
        ],
    },
    {
        "name": "Duo Rose",
        "studio_type": StudioTypeChoices.VIDEO,
        "tagline": "Deux fauteuils rose poudré sur piètement doré, pour les échanges complices, les marques "
                   "beauté et les récits personnels.",
        "description": "Le rose des fauteuils attire l'œil dès la première seconde et adoucit la prise de parole. "
                       "Ce décor convient aux conversations entre amies, aux témoignages, aux marques de mode ou de "
                       "beauté et aux couples qui veulent garder une trace de leur année.",
        "ideal_for": "Témoignage, talk, contenu beauté et mode, vidéo de couple",
        "visible_items": "2 fauteuils rose poudré, table basse en bois, 2 micros sur bras, lampe suspendue, "
                         "2 boîtes à lumière",
        "seating": "2 places",
        "capacity": 2,
        "usage_tags": "DUO PODCAST",
        "image_alt": "Deux fauteuils rose poudré à pieds dorés avec micros sur bras, plateau vidéo Oloustream "
                     "à Ouagadougou",
        "meta_description": "Décor vidéo rose poudré à Ouagadougou pour talks, témoignages, marques beauté et "
                            "vidéos de couple. Studio équipé Oloustream.",
        "photos": [
            ("02-duo-rose-face", "Duo Rose, pour les échanges complices", True),
        ],
    },
    {
        "name": "Duo Rotin",
        "studio_type": StudioTypeChoices.MULTI,
        "tagline": "Deux fauteuils en rotin, des coussins noirs et une lumière ambrée : un décor naturel, ancré "
                   "dans l'artisanat.",
        "description": "Le rotin, le bois et les herbes séchées donnent au plateau une présence naturelle, sans "
                       "surcharge. Le Duo Rotin met en valeur les entrepreneurs, les artisans, les auteurs et tous "
                       "ceux dont l'histoire compte plus que le décor.",
        "ideal_for": "Portrait d'entrepreneur, interview d'auteur, podcast, émission culturelle",
        "visible_items": "2 fauteuils en rotin, coussins noirs, table basse en bois, 2 micros sur bras, "
                         "lampe suspendue",
        "seating": "2 places",
        "capacity": 2,
        "usage_tags": "DUO PODCAST",
        "image_alt": "Deux fauteuils en rotin à coussins noirs autour d'une table en bois, décor artisanal du "
                     "studio Oloustream",
        "meta_description": "Plateau vidéo en rotin et bois à Ouagadougou pour interviews, podcasts et portraits "
                            "d'entrepreneurs. Décor sur place, Ouaga 2000.",
        "photos": [
            ("03-duo-rotin-face", "Duo Rotin, vue de face", True),
            ("03-duo-rotin-plateau-large", "Duo Rotin, le plateau et sa table en bois", True),
            ("03-duo-rotin-vue-ensemble", "Duo Rotin, l'ambiance d'ensemble", True),
        ],
    },
    {
        "name": "Coin Galerie",
        "studio_type": StudioTypeChoices.VIDEO,
        "tagline": "Mur gris anthracite, tableau abstrait et fauteuils terracotta : un cadre sobre pour une "
                   "parole qui engage.",
        "description": "Le fond gris laisse toute la place au visage et au message. Le tableau et les herbes "
                       "colorées apportent la touche qui évite l'effet bureau. C'est le décor à proposer aux "
                       "dirigeants, aux institutions et aux experts.",
        "ideal_for": "Vœux de dirigeant, message institutionnel, interview d'expert, vidéo LinkedIn",
        "visible_items": "2 fauteuils terracotta, table basse en bois, 2 micros sur bras, tableau abstrait, "
                         "composition végétale",
        "seating": "1 à 2 places",
        "capacity": 2,
        "usage_tags": "SOLO DUO INSTITUTIONAL",
        "image_alt": "Fauteuil terracotta devant un mur gris anthracite et un tableau abstrait, studio vidéo "
                     "Oloustream",
        "meta_description": "Décor vidéo sobre à Ouagadougou pour vœux de dirigeants, messages institutionnels "
                            "et interviews d'experts. Studio Oloustream.",
        "photos": [
            ("04-coin-galerie-terracotta", "Coin Galerie, entre gris et couleurs", True),
            # Presque identique à la précédente : gardée sur la fiche, pas dans l'album.
            ("04-coin-galerie-terracotta-2", "Coin Galerie, variante de lumière", False),
        ],
    },
    {
        "name": "Grand Salon",
        "studio_type": StudioTypeChoices.VIDEO,
        "tagline": "Un canapé crème tout en courbes et deux fauteuils terracotta pour réunir la famille, "
                   "l'équipe ou un plateau d'invités.",
        "description": "Le Grand Salon se filme comme un vrai salon : on s'installe, on se répond, on rit. Le "
                       "canapé accueille le groupe, les fauteuils placent l'animateur ou les aînés. Il se prête "
                       "aux talk-shows, aux vidéos de famille et aux bilans d'équipe.",
        "ideal_for": "Talk-show, vidéo de famille, bilan d'équipe, table ronde",
        "visible_items": "Canapé crème, 2 fauteuils terracotta, table basse en bois, micros, console décorée, "
                         "tableau",
        "seating": "Canapé et 2 fauteuils",
        "capacity": 5,
        "usage_tags": "GROUP",
        "image_alt": "Canapé crème et fauteuils terracotta autour d'une table en bois, grand plateau salon du "
                     "studio Oloustream",
        "meta_description": "Plateau salon à Ouagadougou pour talk-show, vidéo de famille et bilan d'équipe : "
                            "canapé, fauteuils et micros. Studio Oloustream.",
        # 05-grand-salon-fauteuils : « réseaux seulement » d'après le guide, donc pas sur le site.
        "photos": [
            ("05-grand-salon-vue-ensemble", "Grand Salon, pour se retrouver à plusieurs", True),
        ],
    },
    {
        "name": "Face-à-face Rouge",
        "studio_type": StudioTypeChoices.AUDIO,
        "tagline": "Rideau rouge, table effet marbre et micro au centre : un tête-à-tête intense, pensé pour "
                   "les podcasts.",
        "description": "Le rouge occupe le fond, la table rapproche les invités et le micro rappelle qu'on est là "
                       "pour parler vrai. Ce décor donne une identité forte aux podcasts, aux débats à deux et aux "
                       "confidences.",
        "ideal_for": "Podcast, face-à-face, entretien de fond, bilan de l'année",
        "visible_items": "2 fauteuils en rotin, table effet marbre à pied doré, micro de table, rideau rouge, "
                         "tableau",
        "seating": "2 places",
        "capacity": 2,
        "usage_tags": "DUO PODCAST",
        "image_alt": "Deux fauteuils en rotin face à une table effet marbre avec micro, rideau rouge, décor "
                     "podcast Oloustream",
        "meta_description": "Décor podcast rouge à Ouagadougou : deux fauteuils en rotin, table effet marbre et "
                            "micro. Réservez le Face-à-face Rouge.",
        "photos": [
            ("06-face-a-face-rouge", "Face-à-face Rouge, micro au centre", True),
            ("06-face-a-face-rouge-detail", "Face-à-face Rouge, vu de profil", True),
        ],
    },
    {
        "name": "Fauteuil Solo",
        "studio_type": StudioTypeChoices.VIDEO,
        "tagline": "Un fauteuil, un micro, une lampe chaude : tout ce qu'il faut pour parler seul face caméra, "
                   "sans se sentir seul.",
        "description": "Ce décor se cadre naturellement à la verticale. Il convient aux messages de vœux, aux "
                       "lettres vidéo pour un proche à l'étranger, aux capsules de formation et aux prises de parole "
                       "sur TikTok, Reels ou Shorts.",
        "ideal_for": "Message face caméra, lettre vidéo, capsule verticale, formation",
        "visible_items": "1 fauteuil terracotta, micro sur pied, table d'appoint, lampe suspendue, console avec "
                         "livres et fleurs",
        "seating": "1 place",
        "capacity": 1,
        "usage_tags": "SOLO",
        "image_alt": "Fauteuil terracotta avec micro sur pied et lampe en rotin allumée, décor solo du studio "
                     "Oloustream",
        "meta_description": "Décor vertical à Ouagadougou pour message face caméra, vœux, Reels et capsules de "
                            "formation. Fauteuil, micro et lumière chaude.",
        "photos": [
            ("07-fauteuil-solo-micro", "Fauteuil Solo, prêt pour votre message", True),
            ("07-fauteuil-solo-vertical", "Fauteuil Solo, cadré pour le mobile", True),
        ],
    },
]

TEXT_FIELDS = ("studio_type", "tagline", "description", "ideal_for", "visible_items", "seating",
               "capacity", "usage_tags", "image_alt", "meta_description")


class Command(BaseCommand):
    help = "Crée ou complète les 7 décors du catalogue 2027 (textes du guide webmaster, photos facultatives)."

    def add_arguments(self, parser):
        parser.add_argument("--photos", help="Dossier des photos recadrées (01-duo-terracotta-face.jpg…).")
        parser.add_argument("--publish", action="store_true", help="Rendre les décors visibles sur le site.")
        parser.add_argument("--overwrite", action="store_true", help="Remplacer aussi les textes déjà saisis.")
        parser.add_argument("--dry-run", action="store_true", help="Afficher ce qui serait fait, sans rien enregistrer.")

    def handle(self, *args, **options):
        photos_dir = Path(options["photos"]).expanduser() if options["photos"] else None
        if photos_dir and not photos_dir.is_dir():
            raise CommandError(f"Dossier introuvable : {photos_dir}")
        files = self._index_files(photos_dir) if photos_dir else {}

        with transaction.atomic():
            hidden = [self._load(decor, position, files, options) for position, decor in enumerate(DECORS, start=1)]
            if options["dry_run"]:
                transaction.set_rollback(True)
                self.stdout.write(self.style.WARNING("Simulation : rien n'a été enregistré."))

        if any(hidden):
            self.stdout.write("Les décors masqués apparaîtront une fois validés : relancez avec --publish, "
                              "ou cochez « Actif » dans le tableau de bord.")

    def _index_files(self, folder):
        return {
            path.stem.lower(): path
            for path in sorted(folder.iterdir())
            if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
        }

    def _load(self, decor, position, files, options):
        studio = Studio.objects.filter(name__iexact=decor["name"]).first()
        created = studio is None
        if created:
            studio = Studio(name=decor["name"], is_active=False)

        for field in TEXT_FIELDS:
            if options["overwrite"] or created or not getattr(studio, field):
                setattr(studio, field, decor[field])
        studio.catalogue_block = CatalogueBlockChoices.ON_SITE
        studio.lighting_included = True
        if created or options["overwrite"] or not studio.position:
            studio.position = position
        if options["publish"]:
            studio.is_active = True
        studio.save()

        added = self._attach_photos(studio, decor["photos"], files, options["overwrite"]) if files else 0
        missing = [stem for stem, _, _ in decor["photos"] if files and stem not in files]

        status = "créé" if created else "complété"
        visibility = "visible" if studio.is_active else "masqué"
        line = f"{position:02d} {decor['name']} : {status}, {visibility}"
        if files:
            line += f", {added} photo{'s' if added > 1 else ''} ajoutée{'s' if added > 1 else ''}"
        self.stdout.write(self.style.SUCCESS(line))
        for stem in missing:
            self.stdout.write(self.style.WARNING(f"   photo absente du dossier : {stem}"))
        return not studio.is_active

    def _attach_photos(self, studio, photos, files, overwrite):
        added = 0
        known = {Path(name).stem.lower() for name in studio.photos.values_list("image", flat=True)}
        if studio.image:
            known.add(Path(studio.image.name).stem.lower())

        def already_there(stem):
            # Django ajoute parfois un suffixe (_aB3xYz1) quand le nom de fichier existe déjà.
            return any(name == stem or name.startswith(stem + "_") for name in known)

        for index, (stem, caption, in_album) in enumerate(photos):
            path = files.get(stem)
            if path is None or already_there(stem):
                continue
            # Fichier affecté puis enregistré avec la fiche : il passe ainsi par la conversion
            # automatique en WebP (apps/core/images.py), comme un envoi depuis le tableau de bord.
            with path.open("rb") as handle:
                upload = File(handle, name=path.name)
                # La première photo devient l'image principale (avec --overwrite, elle remplace l'ancienne).
                if index == 0 and (overwrite or not studio.image):
                    studio.image = upload
                    studio.save()
                else:
                    StudioPhoto.objects.create(
                        studio=studio, image=upload, caption=caption, in_album=in_album, position=index,
                        alt_text=f"{caption}, studio Oloustream à Ouagadougou",
                    )
            known.add(stem)
            added += 1
        return added
