import os
from glob import glob
from pathlib import Path
from uuid import uuid4

from django.utils.safestring import mark_safe
from django.db import models
from app.config.settings import (
    MIRADOR_BASE_URL,
)
from app.webapp.models.digitization import Digitization
from app.webapp.models.witness import Witness
from app.webapp.models.searchable_models import AbstractSearchableModel
from app.webapp.models.utils.constants import REG
from app.webapp.models.utils.functions import get_fieldname
from app.webapp.utils.paths import REGIONS_PATH


def get_name(fieldname, plural=False):
    fields = {
        "RegionExtraction": {
            "en": "region extraction",
            "fr": "extraction de régions",
        },
    }
    return get_fieldname(fieldname, fields, plural)


class RegionExtraction(AbstractSearchableModel):
    class Meta:
        verbose_name = get_name("RegionExtraction")
        verbose_name_plural = get_name("RegionExtraction", True)
        app_label = "webapp"

    def __str__(self, light=False):
        if light:
            if self.json and "title" in self.json:
                return self.json["title"]
            return f'{get_name("RegionExtraction")} #{self.id}'

        witness = self.get_witness()
        if not witness:
            return f'{get_name("RegionExtraction")} #{self.id}'
        return f"{REG.capitalize()} #{self.id} | {witness.__str__()}"

    digitization = models.ForeignKey(
        Digitization,
        related_name="region_extractions",  # to access the region extractions from Digitization
        verbose_name=get_name("Digitization"),
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
    )
    # NOTE machine learning model used to generate annotations
    model = models.CharField(max_length=150)
    is_validated = models.BooleanField(default=False)

    def get_digit(self):
        try:
            return self.digitization
        except AttributeError:
            return None

    def get_witness(self):
        if digit := self.digitization:
            return digit.get_witness()
        return None

    def get_witness_id(self):
        if digit := self.digitization:
            return digit.get_witness().id
        return None

    def img_nb(self):
        return self.get_digit().img_nb() or 0

    def img_zeros(self):
        return self.get_digit().img_zeros() or 0

    def get_manifest_url(self, only_base=False):
        witness = self.get_witness()
        digit = self.get_digit()
        if not witness or not digit:
            return None

        return digit.get_manifest_url(only_base=only_base)

    def get_manifest_json(self):
        digit: Digitization = self.get_digit()
        if not digit:
            return None

        return digit.get_manifest_json()

    def gen_mirador_url(self):
        return f"{MIRADOR_BASE_URL}/index.html?iiif-content={self.get_manifest_url()}&editMode=true&defaultForm=note"

    def get_ref(self):
        if digit := self.get_digit():
            # regions_prefix = f"{wit_abbr}{wit_id}_{digit_abbr}{digit_id}_anno{regions_id}"
            return f"{digit.get_ref()}_anno{self.id}"
        return None

    def region_file(self):
        if Path(f"{REGIONS_PATH}/{self.get_ref()}.json").exists():
            return f"{REGIONS_PATH}/{self.get_ref()}.json"
        if Path(f"{REGIONS_PATH}/{self.get_ref()}.txt").exists():
            return f"{REGIONS_PATH}/{self.get_ref()}.txt"
        return None

    def gen_annotation_id(self, canvas_nb, save_id=False):
        # annotation_id = f"{wit_abbr}{wit_id}_{digit_abbr}{digit_id}_anno{regions_id}_c{canvas_nb}_{uuid4().hex[:8]}"
        annotation_id = f"{self.get_ref()}_c{canvas_nb}_{uuid4().hex}"
        return annotation_id

    def has_region_extractions(self):
        # if there is a regions file named after the current RegionExtraction
        if len(glob(f"{REGIONS_PATH}/{self.get_ref()}*")):
            return True
        return False

    def svg_paths(self):
        # TODO save SVG in different folders
        from app.vectorization.const import SVG_PATH

        return glob(f"{SVG_PATH}/{self.get_ref()}_*.svg")

    def is_vectorized(self):
        """
        :return: True if the region has vectorizations, False otherwise
        """
        from app.webapp.utils.iiif.annotation import create_list_annotations

        svg_files_names = [
            os.path.splitext(os.path.basename(path))[0] for path in self.svg_paths()
        ]
        if not svg_files_names:
            return False

        anno_list = create_list_annotations(self)
        if not anno_list:
            return False

        return sorted(svg_files_names) == sorted(anno_list)

    def get_metadata(self):
        if digit := self.get_digit():
            metadata = digit.get_metadata()
            # {wit_abbr}{wit_id}_{digit_abbr}{digit_id}_anno{regions_id}
            metadata["@id"] = self.get_ref()

            return metadata
        return {}

    def to_json(self, reindex=True, no_img=False):
        """
        Do not take into account no_img for regions because there is no post_save task as for Digitization
        to fill image related properties
        """
        rjson = {} if reindex else self.json or {}
        digit = self.get_digit()

        return {
            "id": self.id,
            "title": self.__str__(),
            "ref": self.get_ref(),
            "class": self.__class__.__name__,
            "type": get_name("RegionExtraction"),
            "url": self.gen_mirador_url(),
            "digitization_id": digit.id if digit else None,
            "img_nb": rjson.get("img_nb", digit.img_nb() if digit else 0),
            "zeros": rjson.get("zeros", digit.img_zeros() if digit else 0),
        }

    def get_annotations(self):
        from app.webapp.utils.iiif.annotation import get_record_annotations

        return get_record_annotations(self)

    def get_imgs(self, is_abs=False, only_one=False, check_in_dir=False):
        if digit := self.get_digit():
            return digit.get_imgs(
                is_abs=is_abs, only_one=only_one, check_in_dir=check_in_dir
            )
        return []

    def view_btn(self):
        from app.webapp.utils.iiif.gen_html import region_extraction_btn

        action = "final" if self.is_validated else "edit"
        btn = region_extraction_btn(
            self, action if self.has_region_extractions() else "no_region_extraction"
        )

        return mark_safe(btn)


def get_witness_ids(document: Witness | Digitization | RegionExtraction) -> list[int]:
    if isinstance(document, Witness):
        return [document.id]
    if isinstance(document, RegionExtraction):
        return [document.get_digit().witness_id]
    return [document.witness_id]
