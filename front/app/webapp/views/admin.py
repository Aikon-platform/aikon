from uuid import UUID

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView, TemplateView, View, UpdateView, DetailView
from django.shortcuts import get_object_or_404, redirect
from django.http import Http404
from django.urls import reverse

from app.similarity.forms import AVAILABLE_SIMILARITY_ALGORITHMS

from app.webapp.models.document_set import DocumentSet
from app.webapp.models.region_set import RegionSet
from app.webapp.models.series import Series
from app.webapp.models.work import Work
from app.webapp.models.region_extraction import RegionExtraction
from app.webapp.models.digitization import Digitization
from app.webapp.models.treatment import Treatment
from app.webapp.models.witness import Witness

from app.webapp.search_filters import (
    WitnessFilter,
    TreatmentFilter,
    WorkFilter,
    SeriesFilter,
    DocumentSetFilter,
    RegionSetFilter,
)
from app.webapp.forms import *
from app.webapp.forms.treatment import TreatmentForm

from app.config.settings import APP_LANG
from webapp.utils.iiif import parse_ref


##########################################################
#                       ADMIN VIEWS                      #
# For record creation, modification, listing and details #
##########################################################


class AbstractView(LoginRequiredMixin, View):
    """Base view for all other record views to inherit from"""

    model = None
    template_name = None

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["view_title"] = self.get_view_title()
        context["model_name"] = str(
            getattr(self, "model_name", self.model._meta.model_name)
        ).lower()
        context["model_title"] = str(
            getattr(self, "model_title", self.model._meta.verbose_name)
        )
        context["page_title"] = str(
            getattr(self, "page_title", self.model._meta.verbose_name_plural.lower())
        )
        context["app_name"] = "webapp"
        context["user"] = (
            self.request.user if self.request.user.is_authenticated else None
        )
        return context

    def get_view_title(self):
        return "Placeholder title"


class AbstractRecordView(AbstractView, DetailView):
    # f"{APP_NAME}/<record_name>/<int:id>/"
    template_name = "webapp/view.html"
    pk_url_kwarg = "id"
    context_object_name = "instance"

    def get_object(self, queryset=None):
        value = self.kwargs.get(self.pk_url_kwarg)
        try:
            pk = int(value)
        except (TypeError, ValueError):
            try:
                pk = UUID(value)
            except (TypeError, ValueError):
                raise Http404("Invalid ID format")

        queryset = queryset or self.get_queryset()
        return get_object_or_404(queryset, pk=pk)

    def get_record(self):
        return getattr(self, "object", None) or self.get_object()

    def get_view_title(self):
        if record := self.get_record():
            return f"{record}"
        return f"View {self.model._meta.verbose_name}"

    def get_success_url(self):
        return reverse(f"{self.model._meta.name}_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["instance"] = self.get_record()
        return kwargs


class AbstractRecordCreate(AbstractView, CreateView):
    # only used for Treatment
    # f"{APP_NAME}/<record_name>/add/"
    template_name = "webapp/form.html"

    def get_view_title(self):
        return (
            f"Add new {self.model._meta.verbose_name.lower()}"
            if APP_LANG == "en"
            else f"Ajout de {self.model._meta.verbose_name.lower()}"
        )

    def get_success_url(self):
        return reverse(f"{self.model._meta.name}_list")


class AbstractRecordUpdate(AbstractRecordView, UpdateView):
    # f"{APP_NAME}/<record_name>/<int:id>/change/"
    # we use f"{APP_NAME}-admin/webapp/<record_name>/<int:id>/change/
    template_name = "webapp/form.html"

    def get_view_title(self):
        return (
            f"Change {self.model._meta.verbose_name.lower()}"
            if APP_LANG == "en"
            else f"Modification {self.model._meta.verbose_name.lower()}"
        )


class AbstractRecordList(AbstractView, TemplateView):
    # f"{APP_NAME}/<record_name>/"
    template_name = "webapp/list.html"

    def get_view_title(self):
        return (
            f"List of {self.model._meta.verbose_name_plural.lower()}"
            if APP_LANG == "en"
            else f"Liste de {self.model._meta.verbose_name_plural.lower()}"
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_fields"] = []

        return context


class WitnessCreate(AbstractRecordCreate):
    model = Witness
    form_class = WitnessForm


class WitnessUpdate(AbstractRecordUpdate):
    model = Witness
    form_class = WitnessForm


class WitnessList(AbstractRecordList):
    model = Witness

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_fields"] = WitnessFilter().to_form_fields()

        return context


class WitnessRegionExtractionView(AbstractRecordView):
    # f"witness/<int:wid>/regions/"
    # display only all RegionExtraction objects for a given Witness
    model = Witness
    template_name = "webapp/witness.html"
    pk_url_kwarg = "id"
    fields = []

    def get_view_title(self):
        return (
            f"View {self.model._meta.verbose_name.lower()} regions"
            if APP_LANG == "en"
            else f"Visualiser les régions du {self.model._meta.verbose_name.lower()}"
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["region_extraction_ids"] = []
        context["is_validated"] = True
        context["img_nb"] = None

        wit = self.get_record()
        wit.set_json_region_extractions()
        context["view_title"] = f"{wit}"
        context["witness"] = wit.get_json(
            request_user=self.request.user,
            full_metadata=True,
        )
        if len(context["witness"]["digits"]) == 0:
            # TODO handle case where no digitization is available
            pass

        dids = context["witness"]["digits"]
        context["witness"]["digits"] = {}

        for did in dids:
            if digit := Digitization.objects.filter(pk=did).first():
                djson = digit.get_json()
                context["witness"]["digits"][did] = {
                    "manifest": digit.get_manifest_url(),
                    "img_prefix": digit.get_ref(),
                    "img_nb": djson["img_nb"] or 0,
                    "img_zeros": djson["zeros"] or 0,
                }

        for rid in context["witness"]["region_extraction"]:
            region_extraction = RegionExtraction.objects.filter(pk=rid).first()
            if not region_extraction:
                continue

            context["region_extraction_ids"].append(rid)
            if not region_extraction.is_validated:
                context["is_validated"] = False

        return context


class RegionExtractionView(AbstractRecordView):
    # f"witness/<int:wid>/regions/<int:rid>/"
    # display only one RegionExtraction object
    model = RegionExtraction
    template_name = "webapp/witness.html"
    fields = []
    pk_url_kwarg = "rid"

    def get_view_title(self):
        return (
            f"View {self.model._meta.verbose_name.lower()}"
            if APP_LANG == "en"
            else f"Visualiser les {self.model._meta.verbose_name.lower()}"
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["witness_id"] = self.kwargs["wid"]
        context["region_extraction_id"] = self.kwargs["rid"]

        regions = self.get_record()
        wit = regions.get_witness()
        model = f" ({regions.model})" if regions.model else ""
        context["view_title"] = (
            f"“{wit}” regions{model}"
            if APP_LANG == "en"
            else f"Régions de « {wit} »{model}"
        )
        context["witness"] = wit.get_json(reindex=True)
        context["is_validated"] = regions.is_validated

        if digit := regions.get_digit():
            context["witness"]["digits"] = {}
            djson = digit.get_json()
            context["witness"]["digits"][digit.id] = {
                "manifest": digit.get_manifest_url(),
                "img_prefix": digit.get_ref(),
                "img_nb": djson["img_nb"] or 0,
                "img_zeros": djson["zeros"] or 0,
            }
        return context


class TreatmentCreate(AbstractRecordCreate):
    model = Treatment
    form_class = TreatmentForm
    template_name = "webapp/treatment_form.html"

    def form_valid(self, form):
        self.object = form.save(commit=False)
        self.object.requested_by = self.request.user
        self.object = form.save()

        return super().form_valid(form)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = (
            self.request.user if self.request.user.is_authenticated else None
        )
        kwargs["document_set"] = self.request.GET.get("document_set")
        kwargs["region_set"] = self.request.GET.get("region_set")
        kwargs["task_type"] = self.request.GET.get("task_type")
        kwargs["notify_email"] = self.request.GET.get("notify_email")
        kwargs["prefill"] = self.request.GET

        return kwargs

    def get_success_url(self):
        # Return the URL for the TreatmentList view
        return reverse("webapp:treatment_list")

    def dispatch(self, request, *args, **kwargs):
        if request.user.username == "guest":
            messages.warning(request, "Guest users do not have access to this page.")
            # raise PermissionDenied("Access denied for guest users.")
            return redirect("webapp:home")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # TODO when relaunching task, prefill with previous values
        # context["record_name"] = self.model._meta.verbose_name.lower()
        # context["model_name"] = str(
        #         getattr(self, "model_name", self.model._meta.model_name)
        #     ).lower()
        context["available_algorithms"] = AVAILABLE_SIMILARITY_ALGORITHMS
        return context


class TreatmentList(AbstractRecordList):
    model = Treatment

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_fields"] = TreatmentFilter().to_form_fields()

        return context


class TreatmentView(AbstractRecordView):
    model = Treatment
    template_name = "webapp/treatment.html"
    fields = []

    def get_view_title(self):
        return (
            f"{self.model._meta.verbose_name} results"
            if APP_LANG == "en"
            else f"Résultats du {self.model._meta.verbose_name.lower()}"
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        treatment = self.get_record()

        context["treatment_id"] = treatment.id
        context["task_type"] = treatment.task_type
        context["treatment_status"] = treatment.status

        documents = {}
        for document in treatment.get_objects():
            documents.setdefault(
                f"{document._meta.verbose_name} #{document.id}",
                document.to_json(),  # NOTE hmmmm is it safe to call to_json() here?
            )

        context["documents"] = documents

        return context


class WorkList(AbstractRecordList):
    model = Work

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_fields"] = WorkFilter().to_form_fields()

        return context


class WorkView(AbstractRecordView):
    model = Work
    template_name = "webapp/list.html"
    fields = []

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        work = self.get_record()
        witnesses = {}
        context["view_title"] = (
            f"“{work}” witnesses" if APP_LANG == "en" else f"Témoins de « {work} »"
        )
        context["edit_url"] = work.get_absolute_edit_url()
        context["type"] = self.model._meta.verbose_name.lower()
        context["model_name"] = "witness"

        return context


class SeriesList(AbstractRecordList):
    model = Series

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_fields"] = SeriesFilter().to_form_fields()

        return context


class SeriesView(AbstractRecordView):
    model = Series
    template_name = "webapp/list.html"
    fields = []

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        series = self.get_record()
        witnesses = {}
        context["view_title"] = (
            f"“{series}” volumes" if APP_LANG == "en" else f"Volumes de « {series} »"
        )
        context["edit_url"] = series.get_absolute_edit_url()
        context["type"] = self.model._meta.verbose_name.lower()
        context["model_name"] = "witness"

        return context


class DocumentSetList(AbstractRecordList):
    model = DocumentSet

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_fields"] = DocumentSetFilter().to_form_fields()

        return context


class DocumentSetView(AbstractRecordView):
    model = DocumentSet
    template_name = "webapp/document_set.html"
    fields = []

    # def get_context_data(self, **kwargs):
    #     context = super().get_context_data(**kwargs)
    #     # context["urls"] = self.get_record().get_treated_url()
    #
    #     return context


class RegionSetList(AbstractRecordList):
    model = RegionSet

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_fields"] = RegionSetFilter().to_form_fields()

        return context


class RegionSetView(AbstractRecordView):
    # TODO RegionSet
    model = RegionSet
    template_name = "webapp/region_set.html"
    fields = []


class RegionView(LoginRequiredMixin, TemplateView):
    # f"{APP_NAME}/region/<img_ref>/"
    template_name = "webapp/region.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        img_ref = self.kwargs["img_ref"]
        wit = get_object_or_404(Witness, pk=parse_ref(img_ref)["wit"][1])
        context["img_ref"] = img_ref
        context["view_title"] = f"{wit}"
        return context
