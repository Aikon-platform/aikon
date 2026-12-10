from django.urls import path, reverse_lazy, re_path
from django.contrib.auth import views as auth_views

from app.webapp.views import *

app_name = "webapp"

# TODO delete the unused endpoints
urlpatterns = [
    path("", admin_app, name="home"),
    path(f"{APP_NAME}/logout", logout_view, name="logout"),
    path(
        f"{APP_NAME}/password-reset/",
        auth_views.PasswordResetView.as_view(
            template_name="admin/auth/password_reset.html",
            success_url=reverse_lazy("webapp:password-reset-done"),
            email_template_name="admin/auth/password_reset_email.html",
        ),
        name="password-reset",
    ),
    path(
        f"{APP_NAME}/password-reset/done",
        auth_views.PasswordResetDoneView.as_view(
            template_name="admin/auth/password_reset_done.html"
        ),
        name="password-reset-done",
    ),
    path(
        f"{APP_NAME}/reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="admin/auth/password_reset_confirm.html",
            success_url=reverse_lazy("webapp:password-reset-complete"),
        ),
        name="password-reset-confirm",
    ),
    path(
        f"{APP_NAME}/reset-done/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="admin/auth/password_reset_complete.html"
        ),
        name="password-reset-complete",
    ),
    path(f"{APP_NAME}/profile/change", edit_profile, name="edit-profile"),
    path(f"{APP_NAME}/rgpd", rgpd),
    path(
        f"{APP_NAME}/export-selected-regions",
        export_selected_regions,
        name="export-selected-regions",
    ),
    path(
        f"{APP_NAME}/<str:region_extraction_ref>/list/",
        get_regions_img_list,
        name="regions-list",
    ),
    path(
        f"{APP_NAME}/witness/<int:wid>/list/",
        get_witness_img_list,
        name="witness-list",
    ),
    path(
        # digit_ref = {wit_abbr}{wit_id}_{digit_abbr}{digit_id}
        f"{APP_NAME}/iiif/<str:digit_ref>/manifest.json",
        manifest_digitization,
        name="manifest-digitization",
    ),
    path(
        f"{APP_NAME}/iiif/populate/<int:regions_id>",
        populate_annotation,
        name="populate-annotation",
    ),
    path(
        f"{APP_NAME}/iiif/validate/<str:region_extraction_ref>",
        validate_region_extraction,
        name="validate-region-extraction",
    ),
    path(
        f"{APP_NAME}/iiif/<str:region_extraction_ref>/list/anno-<int:canvas_nb>.json",
        canvas_annotations,
        name="canvas-annotations",
    ),
    path(
        f"{APP_NAME}/iiif/regions/<int:regions_id>",
        export_region_extraction_img,
        name="region-extraction-imgs",
    ),
    path(
        f"{APP_NAME}/index-witness/<int:wit_id>",
        index_witness_regions,
        name="index-witness-regions",
    ),
    path(
        f"{APP_NAME}/reindex-regions/<str:obj_ref>",
        reindex_regions,
        name="reindex-regions",
    ),
    path(
        f"{APP_NAME}/index-regions/<str:region_extraction_ref>",
        index_region_extraction,
        name="index-regions",
    ),
    path(
        f"{APP_NAME}/index-regions",
        index_region_extraction,
        name="index-regions",
    ),
    path(
        f"{APP_NAME}/delete-annotations-regions/<str:obj_ref>",
        delete_annotations_regions,
        name="delete-annotations-regions",
    ),
    path(
        f"{APP_NAME}/autocomplete/place/",
        PlaceAutocomplete.as_view(),
        name="place-autocomplete",
    ),
    path(
        f"{APP_NAME}/autocomplete/language/",
        LanguageAutocomplete.as_view(),
        name="language-autocomplete",
    ),
    path(
        f"{APP_NAME}/autocomplete/document-set/",
        DocumentSetAutocomplete.as_view(),
        name="document-set-autocomplete",
    ),
    path(
        f"{APP_NAME}/autocomplete/region-set/",
        RegionSetAutocomplete.as_view(),
        name="region-set-autocomplete",
    ),
    path(
        f"{APP_NAME}/autocomplete/witness/",
        WitnessAutocomplete.as_view(),
        name="witness-autocomplete",
    ),
    path(
        f"{APP_NAME}/autocomplete/series/",
        SeriesAutocomplete.as_view(),
        name="series-autocomplete",
    ),
    path(
        f"{APP_NAME}/autocomplete/work/",
        WorkAutocomplete.as_view(),
        name="work-autocomplete",
    ),
    path(
        f"{APP_NAME}/set-title/<int:set_id>",
        set_title,
        name="set-title",
    ),
    path("retrieve_place_info/", retrieve_place_info, name="retrieve-place-info"),
    path("eida/iiif/auto/manuscript/<str:old_id>/manifest.json", legacy_manifest),
    path(
        f"{APP_NAME}/autocomplete/edition/",
        EditionAutocomplete.as_view(),
        name="edition-autocomplete",
    ),
    path(
        f"{APP_NAME}/treatment/<str:treatment_id>/cancel",
        cancel_treatment,
        name="cancel-treatment",
    ),
    path(
        f"{APP_NAME}/treatment/<str:treatment_id>/relaunch",
        relaunch_treatment,
        name="relaunch-treatment",
    ),
]

# DELETE VIEWS
urlpatterns += [
    path(
        f"{APP_NAME}/treatment/<str:rec_id>/delete",
        delete_treatment,
        name="delete-treatment",
    ),
    path(
        f"{APP_NAME}/documentset/<str:rec_id>/delete",
        delete_doc_set,
        name="delete-doc_set",
    ),
    path(
        f"{APP_NAME}/regionset/<str:rec_id>/delete",
        delete_region_set,
        name="delete-region_set",
    ),
    path(
        f"{APP_NAME}/work/<str:rec_id>/delete",
        delete_work,
        name="delete-work",
    ),
    path(
        f"{APP_NAME}/witness/<str:rec_id>/delete",
        delete_witness,
        name="delete-witness",
    ),
    path(
        f"{APP_NAME}/series/<str:rec_id>/delete",
        delete_series,
        name="delete-series",
    ),
    path(
        f"{APP_NAME}/edition/<str:rec_id>/delete",
        delete_edition,
        name="delete-edition",
    ),
]

# ADMIN VIEWS
urlpatterns += [
    path(f"{APP_NAME}/witness/", WitnessList.as_view(), name="witness_list"),
    # path(f"{APP_NAME}/witness/add/", WitnessCreate.as_view(), name="witness_create"),
    path(
        f"{APP_NAME}/witness/<int:id>/change/",
        WitnessUpdate.as_view(),
        name="witness_update",
    ),
    path(
        f"{APP_NAME}/witness/<int:wid>/regions/<int:rid>/",
        RegionExtractionView.as_view(),
        name="region_extraction_view",
    ),
    path(
        f"{APP_NAME}/witness/<int:id>/regions/",
        WitnessRegionExtractionView.as_view(),
        name="witness_region_extraction_view",
    ),
    path(f"{APP_NAME}/treatment/", TreatmentList.as_view(), name="treatment_list"),
    path(
        f"{APP_NAME}/treatment/add/", TreatmentCreate.as_view(), name="treatment_create"
    ),
    path(
        f"{APP_NAME}/treatment/<str:id>", TreatmentView.as_view(), name="treatment_view"
    ),
    path(f"{APP_NAME}/work/", WorkList.as_view(), name="work_list"),
    path(f"{APP_NAME}/work/<str:id>", WorkView.as_view(), name="work_view"),
    path(f"{APP_NAME}/series/", SeriesList.as_view(), name="series_list"),
    path(f"{APP_NAME}/series/<str:id>", SeriesView.as_view(), name="series_view"),
    path(
        f"{APP_NAME}/document-set/", DocumentSetList.as_view(), name="document_set_list"
    ),
    path(
        f"{APP_NAME}/document-set/<str:id>",
        DocumentSetView.as_view(),
        name="document_set_view",
    ),
    path(f"{APP_NAME}/region-set/", RegionSetList.as_view(), name="region_set_list"),
    path(
        f"{APP_NAME}/region-set/<str:id>",
        RegionSetView.as_view(),
        name="region_set_view",
    ),
    re_path(
        rf"^{APP_NAME}/region/(?P<img_ref>wit\d+_[a-z]{{3}}\d+_\d+_\d+,\d+,\d+,\d+)/$",
        RegionView.as_view(),
        name="region_view",
    ),
]

# ENDPOINTS
urlpatterns += [
    path(
        f"document-set/new",
        save_document_set,
        name="new-document-set",
    ),
    path(
        f"document-set/<int:dsid>/edit",
        save_document_set,
        name="change-document-set",
    ),
    path(
        "document-set/<int:dsid>/duplicate",
        duplicate_document_set,
        name="duplicate-document-set",
    ),
    path(
        f"document-set/<int:dsid>/info",
        get_document_set_info,
        name="document-set-info",
    ),
    path(
        f"region-set/new",
        save_region_set,
        name="new-region-set",
    ),
    path(
        f"region-set/<int:rsid>/edit",
        save_region_set,
        name="change-region-set",
    ),
    path(
        f"region-set/<int:rsid>/info",
        get_region_set_info,
        name="region-set-info",
    ),
    path(
        f"{APP_NAME}/witness/<int:wid>/regions/<int:rid>/canvas",
        get_canvas_regions,
        name="canvas_regions",
    ),
    path(
        f"{APP_NAME}/witness/<int:wid>/regions/canvas",
        get_canvas_witness_regions,
        name="canvas_witness_regions",
    ),
    path(
        f"{APP_NAME}/witness/<int:wid>/regions/add",
        create_manual_region_extraction,
        name="witness_manual_region_extraction",
    ),
    path(
        f"{APP_NAME}/witness/<int:wid>/digitization/<int:did>/regions/add",
        create_manual_region_extraction,
        name="digit_manual_region_extraction",
    ),
    path(
        f"{APP_NAME}/witness/<int:wid>/regions/<int:rid>/add",
        create_manual_region_extraction,
        name="region_extraction_manual_region_extraction",
    ),
    path(
        f"{APP_NAME}/regions/<int:rid>/delete",
        delete_region_extraction,
        name="delete_region_extraction",
    ),
    path(
        f"{APP_NAME}/regions/export",
        export_region_extraction,
        name="export_region_extraction",
    ),
    path(
        f"{APP_NAME}/witness/<int:wid>/json", get_json_witness, name="get_json_witness"
    ),
    path(
        f"{APP_NAME}/witness/<int:wid>/digitization/<int:did>/json/extracted-regions",
        get_json_digit_regions,
        name="get_json_digit_regions",
    ),
    path(
        f"{APP_NAME}/document-set/<int:dsid>/json/similarities",
        get_json_docset_simil,
        name="get_json_docset_simil",
    ),
    path(
        f"{APP_NAME}/witness/<int:wid>/regions/<int:rid>/json/vectorized-images",
        get_json_vecto,
        name="get_json_vecto",
    ),
    path(
        f"{APP_NAME}/document-set/<int:dsid>/json",
        get_json_document_set,
        name="get_json_document_set",
    ),
    path(
        f"{APP_NAME}/document-set/<int:dsid>/zip",
        export_docset,
        name="export_docset",
    ),
    path(
        f"{APP_NAME}/document-set/<int:dsid>/json/similarity",
        get_json_docset_simil,
        name="get_json_document_set_similarity",
    ),
    path(
        f"{APP_NAME}/region-set/<int:rsid>/json",
        get_json_region_set,
        name="get_json_region_set",
    ),
    path(
        f"{APP_NAME}/region-set/<int:rsid>/zip",
        export_region_set,
        name="export_region_set",
    ),
    path(
        f"{APP_NAME}/region-set/<int:rsid>/json/similarity",
        get_json_region_set_simil,
        name="get_json_region_set_similarity",
    ),
    path(
        f"{APP_NAME}/raw/<str:model_name>/<int:rid>", get_json_record, name="record-raw"
    ),
    path(
        f"{APP_NAME}/witness/select",
        witness_select_fields,
        name="witness_select_fields",
    ),
    path(
        f"{APP_NAME}/witness/<int:wid>/update",
        witness_update,
        name="witness_update",
    ),
]

# SEARCH
urlpatterns += [
    # path("search/<record-name>/", search_<record-name>, name="search-<record-name>"),
    path("search/witness/", search_witnesses, name="search-witnesses"),
    path("search/treatment/", search_treatments, name="search-treatments"),
    path("search/work/", search_works, name="search-works"),
    path("search/series/", search_series, name="search-series"),
    path("search/documentset/", search_document_set, name="search-document-sets"),
    path("search/regionset/", search_region_set, name="search-region-sets"),
    path("search/digitization/", search_digitizations, name="search-digitizations"),
    path(
        "search/regions/", search_region_extractions, name="search-region-extractions"
    ),
    path("search/user/", search_user, name="search-user"),
    path("search/json-generation/", json_regeneration, name="regenerate_json"),
    path(
        "search/witness-json-generation/<int:wid>",
        witness_json_regeneration,
        name="witness-regenerate_json",
    ),
]

# SUPERADMIN VIEWS
urlpatterns += [
    path("superadmin/empty-works/", list_empty_works, name="empty-works"),
    path("superadmin/works/", list_works, name="list-works"),
]
