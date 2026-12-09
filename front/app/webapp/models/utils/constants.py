from app.config.settings import APP_LANG, ADDITIONAL_MODULES

#############################
#        MODEL NAMES        #
#############################

MODEL_NAMES = {
    "Work": {"en": "work", "fr": "œuvre"},
    "Witness": {"en": "witness", "fr": "témoin"},
    "Language": {"en": "language", "fr": "langue"},
    "ConservationPlace": {"en": "conservation place", "fr": "lieu de conservation"},
    "Manifest": {"en": "manifest", "fr": "manifest"},
    "Manuscript": {"en": "manuscript", "fr": "manuscrit"},
    "Volume": {"en": "volume", "fr": "volume"},
    "Print": {"en": "print", "fr": "imprimé"},
    "Person": {"en": "historical actor", "fr": "acteur historique"},
    "Series": {"en": "series", "fr": "série"},
    "Content": {"en": "content", "fr": "contenu"},
    "Tag": {"en": "tag", "fr": "tag"},
    "Place": {"en": "place", "fr": "lieu"},
    "Digitization": {"en": "digitization", "fr": "numérisation"},
    "Edition": {"en": "edition", "fr": "édition"},
    "Role": {"en": "role", "fr": "rôle"},
    "Image": {"en": "image", "fr": "image"},
    "Pdf": {"en": "PDF", "fr": "PDF"},
    "RegionExtraction": {"en": "region extraction", "fr": "extraction des régions"},
    "User": {"en": "user", "fr": "utilisateur"},
    "UserProfile": {"en": "user profile", "fr": "profil utilisateur"},
    "Group": {"en": "group", "fr": "groupe"},
    "Treatment": {"en": "treatment", "fr": "traitement"},
    "DocumentSet": {"en": "document set", "fr": "sélection de documents"},
    "RegionSet": {"en": "region set", "fr": "sélection de regions"},
}

MAN = MODEL_NAMES["Manifest"][APP_LANG]
MS = MODEL_NAMES["Manuscript"][APP_LANG]
VOL = MODEL_NAMES["Volume"][APP_LANG]
WIT = MODEL_NAMES["Witness"][APP_LANG]
PR = MODEL_NAMES["Print"][APP_LANG]
SER = MODEL_NAMES["Series"][APP_LANG]
CONT = MODEL_NAMES["Content"][APP_LANG]
WORK = MODEL_NAMES["Work"][APP_LANG]
TAG = MODEL_NAMES["Tag"][APP_LANG]
PLA = MODEL_NAMES["Place"][APP_LANG]
CONS_PLA = MODEL_NAMES["ConservationPlace"][APP_LANG]
DIG = MODEL_NAMES["Digitization"][APP_LANG]
ED = MODEL_NAMES["Edition"][APP_LANG]
LANG = MODEL_NAMES["Language"][APP_LANG]
PERS = MODEL_NAMES["Person"][APP_LANG]
ROLE = MODEL_NAMES["Role"][APP_LANG]
IMG = MODEL_NAMES["Image"][APP_LANG]
PDF = MODEL_NAMES["Pdf"][APP_LANG]
REG = MODEL_NAMES["RegionExtraction"][APP_LANG]
USR = MODEL_NAMES["User"][APP_LANG]
GRP = MODEL_NAMES["Group"][APP_LANG]
TRMT = MODEL_NAMES["Treatment"][APP_LANG]
SET = MODEL_NAMES["DocumentSet"][APP_LANG]
PRFL = MODEL_NAMES["UserProfile"][APP_LANG]
RSET = MODEL_NAMES["RegionSet"][APP_LANG]

ENTITY_NAMES = {
    "MAN": MAN,
    "MS": MS,
    "VOL": VOL,
    "WIT": WIT,
    "PR": PR,
    "SER": SER,
    "CONT": CONT,
    "WORK": WORK,
    "TAG": TAG,
    "PLA": PLA,
    "CONS_PLA": CONS_PLA,
    "DIG": DIG,
    "ED": ED,
    "LANG": LANG,
    "PERS": PERS,
    "ROLE": ROLE,
    "IMG": IMG,
    "PDF": PDF,
    "REG": REG,
    "USR": USR,
    "GRP": GRP,
    "TRMT": TRMT,
    "SET": SET,
    "RSET": RSET,
}

MODEL_DESC = {
    "Work": {
        "en": "Abstract intellectual production, encompassing its core ideas and content across various manifestations.",
        "fr": "Production intellectuelle abstraite, incarnée dans son ensemble ou en partie au sein de témoins matériels.",
    },
    "Witness": {
        "en": "Physical objects or primary sources preserved in institutions.",
        "fr": "Objet physique unique, conservé au sein d'une institution, incarnant la version singulière d'une ou plusieurs œuvres",
    },
    "Series": {
        "en": "Group of witnesses sharing a common coherence, such as volumes of an edition or manuscript fragments held in different institutions.",
        "fr": "Ensemble de témoins liés par leur contexte de production et histoire de transmission, à l'instar des volumes d'une édition ou des fragments dispersés d'un manuscrit.",
    },
    "Treatment": {
        "en": "Automated task applied to a witness or set.",
        "fr": "Tâche automatique appliquée à un témoin ou un set.",
    },
    "DocumentSet": {
        "en": "Personal collection of witnesses, works and series created by the user.",
        "fr": "Collection personnelle de témoins, oeuvres et séries constituée par un utilisateur.",
    },
    "RegionSet": {
        "en": "Personal collection of regions created by the user.",
        "fr": "Collection personnelle de régions constituée par un utilisateur.",
    },
}

WIT_DESC = MODEL_DESC["Witness"][APP_LANG]
SER_DESC = MODEL_DESC["Series"][APP_LANG]
WORK_DESC = MODEL_DESC["Work"][APP_LANG]
TRMT_DESC = MODEL_DESC["Treatment"][APP_LANG]
SET_DESC = MODEL_DESC["DocumentSet"][APP_LANG]
RSET_DESC = MODEL_DESC["RegionSet"][APP_LANG]

ENTITY_DESC = {
    "WIT_DESC": WIT_DESC,
    "SER_DESC": SER_DESC,
    "WORK_DESC": WORK_DESC,
    "TRMT_DESC": TRMT_DESC,
    "SET_DESC": SET_DESC,
    "RSET_DESC": RSET_DESC,
}

# ABBREVIATION
MS_ABBR = "ms"
WPR_ABBR = "wpr"
TPR_ABBR = "tpr"
VOL_ABBR = "vol"
WIT_ABBR = "wit"
IMG_ABBR = "img"
PDF_ABBR = "pdf"
MAN_ABBR = "man"
PAG_ABBR = "pag"
FOL_ABBR = "fol"
OTH_ABBR = "oth"
PUB_ABBR = "pub"
AUT_ABBR = "aut"
ILL_ABBR = "ill"
SEL_ABBR = "sel"
COP_ABBR = "cop"
DRA_ABBR = "dra"
ENG_ABBR = "eng"
TRA_ABBR = "tra"

TPR = (
    f"letterpress {PR}" if APP_LANG == "en" else "typographie"
)  # "composition typographique"?
WPR = f"woodblock {PR}" if APP_LANG == "en" else "bois gravés"

PAGE = "page" if APP_LANG == "en" else "paginé"
FOLIO = "folio" if APP_LANG == "en" else "folioté"
OTHER = "other" if APP_LANG == "en" else "autre"

PUBLI = "publisher" if APP_LANG == "en" else "éditeur/diffuseur"
AUTHOR = "author" if APP_LANG == "en" else "auteur"
ILLUM = "illuminator" if APP_LANG == "en" else "enlumineur"
SELLER = "bookseller" if APP_LANG == "en" else "libraire"
COPYIST = "copyist" if APP_LANG == "en" else "copiste"
DRAWER = "drawer" if APP_LANG == "en" else "dessinateur"
ENGRAVER = "engraver" if APP_LANG == "en" else "graveur"
TRANSLATOR = "translator" if APP_LANG == "en" else "traducteur"

WIT_TYPE = (
    (MS_ABBR, MS.capitalize()),
    (TPR_ABBR, TPR.capitalize()),
    (WPR_ABBR, WPR.capitalize()),
)

MAP_WIT_TYPE = {
    MS_ABBR: MS.capitalize(),
    TPR_ABBR: TPR.capitalize(),
    WPR_ABBR: WPR.capitalize(),
}

MAP_PAGE_TYPE = {
    PAG_ABBR: PAGE.capitalize(),
    FOL_ABBR: FOLIO.capitalize(),
    OTH_ABBR: OTHER.capitalize(),
}

REGIONS = (
    "Image regions extraction" if APP_LANG == "en" else "Extraction de régions d'images"
)
SIMILARITY = (
    "Compute similarity score" if APP_LANG == "en" else "Calcul de score de similarité"
)
VECTORIZATION = "Vectorization" if APP_LANG == "en" else "Vectorisation"
IMPORT = "Import" if APP_LANG == "en" else "Import"
REMAP = (
    "Remap region pairs on corrected regions"
    if APP_LANG == "en"
    else "Réassigner les paires aux régions corrigées"
)

TASK_TYPE = {
    "region_extraction": REGIONS,
    "similarity": SIMILARITY,
    "vectorization": VECTORIZATION,
    "import": IMPORT,
    "remap": REMAP,
}

# tasks run by the app itself, without the API
LOCAL_TASKS = ["import"] + (["remap"] if "similarity" in ADDITIONAL_MODULES else [])
SUPERUSER_TASKS = ["remap"]

TRMT_TYPE = ()

for x in ADDITIONAL_MODULES + LOCAL_TASKS:
    trmt = (x, TASK_TYPE.get(x, x))
    TRMT_TYPE += (trmt,)

TRMT_STATUS = (
    ("CANCELLED", "CANCELLED"),
    ("ERROR", "ERROR"),
    ("IN PROGRESS", "IN PROGRESS"),
    ("PENDING", "PENDING"),
    ("STARTED", "STARTED"),
    ("SUCCESS", "SUCCESS"),
)

DIGIT_TYPE = (
    (IMG_ABBR, IMG.capitalize()),
    (PDF_ABBR, PDF.capitalize()),
    (MAN_ABBR, MAN.capitalize()),
)

DIGIT_ABBR = {
    IMG: IMG_ABBR,
    PDF: PDF_ABBR,
    MAN: MAN_ABBR,
}

PAGE_TYPE = (
    (PAG_ABBR, PAGE.capitalize()),
    (FOL_ABBR, FOLIO.capitalize()),
    (OTH_ABBR, OTHER.capitalize()),
)

ROLES = (
    (PUB_ABBR, PUBLI),
    (AUT_ABBR, AUTHOR),
    (ILL_ABBR, ILLUM),
    (SEL_ABBR, SELLER),
    (COP_ABBR, COPYIST),
    (DRA_ABBR, DRAWER),
    (ENG_ABBR, ENGRAVER),
    (TRA_ABBR, TRANSLATOR),
)

#############################
#        HELP TEXTS         #
#############################

DATE_INFO = (
    "Enter a year in numeric format. Example: '1401' to '1500' to indicate the 15<sup>th</sup> century."
    if APP_LANG == "en"
    else "Saisissez une année au format numérique. Exemple : '1401' à '1500' pour indiquer le 15<sup>ème</sup> siècle."
)
PUBLISHED_INFO = (
    "Record details will be accessible to other users of the database."
    if APP_LANG == "en"
    else "Les informations seront accessibles aux autres utilisateurs de la base."
)
IMG_INFO = (
    "Send images up to 2 GB."
    if APP_LANG == "en"
    else "Envoyez des images jusqu'à 2 Go."
)
MANIFEST_DESC = (
    "A manifest allow to describe and share scans with their metadata based on the IIIF standard."
    if APP_LANG == "en"
    else "Un manifeste permet de décrire et de partager des numérisations avec leurs métadonnées selon la norme IIIF."
)
MANIFEST_INFO = f"""<div class='tooltip'>
                        <i class='fa-solid fa-circle-info'></i>
                        <span class='tooltiptext'>{MANIFEST_DESC}</span>
                    </div>
                    E.g.: <a href='https://gallica.bnf.fr/iiif/ark:/12148/btv1b60004321/manifest.json' target='_blank'>
                    https://gallica.bnf.fr/iiif/ark:/12148/btv1b60004321/manifest.json</a>"""
SOURCE_INFO = "Example: Gallica." if APP_LANG == "en" else "Exemple : Gallica."
CATEGORY_INFO = f"""<div class='category-info'>
                        <h3>
                            <i class="fa-solid fa-list"></i>
                            {"Annotation categories" if APP_LANG == "en" else "Catégories d'annotation"}
                        </h3>
                        <p>
                            <ol>
                                <li>{'Overall visual match' if APP_LANG == 'en' else 'Correspondance visuelle globale'}</li>
                                <li>{"Visual match on part of the image" if APP_LANG == "en" else "Correspondance visuelle sur une partie de l'image"}</li>
                                <li>{'Semantic and non visual match' if APP_LANG == 'en' else 'Correspondance sémantique et non visuelle'}</li>
                                <li>{'None of the above' if APP_LANG == 'en' else 'Aucune de ces catégories'}</li>
                                <li>{'X category' if APP_LANG == 'en' else 'Catégorie X'}</li>
                            </ol>
                        </p>
                    </div>"""

NO_USER = "Unknown user" if APP_LANG == "en" else "Utilisateur inconnu"

###################################
#        VALIDATION ERRORS        #
###################################

DATE_ERROR = (
    "Minimum date cannot be greater than maximum date."
    if APP_LANG == "en"
    else "La date minimale ne peut pas être supérieure à la date maximale."
)
PAGE_ERROR = (
    "Page value must be numeric or end with 'r' or 'v'."
    if APP_LANG == "en"
    else "Les bornes de pages doivent être définies numériquement ou par terminer par 'r' ou 'v'."
)

##########################
#        MESSAGES        #
##########################

CONS_PLA_MSG = (
    "Unknown place of conservation"
    if APP_LANG == "en"
    else "Lieu de conservation inconnu"
)
AUTHOR_MSG = "Unknown author" if APP_LANG == "en" else "Auteur inconnu"
IMG_MSG = "Manage images" if APP_LANG == "en" else "Gérer les images"
WIT_CHANGE = f"Modify {WIT}" if APP_LANG == "en" else f"Modifier le {WIT}"
