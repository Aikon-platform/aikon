import json
import os

from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.shortcuts import render
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required, user_passes_test

from app.webapp.templatetags.filters import jpg_to_none

from app.webapp.models.region_extraction import RegionExtraction
from app.webapp.models.witness import Witness

from app.webapp.utils.functions import (
    credentials,
    zip_images_and_files,
    is_url,
    get_files_in_dir,
    get_files_with_prefix,
)
from app.webapp.utils.logger import log
from app.webapp.utils.iiif.annotation import formatted_annotations

from app.vectorization.const import SVG_PATH
from app.vectorization.utils import (
    vectorization_request_for_one,
    delete_and_relaunch_request,
    reset_vectorization,
)
from app.webapp.utils.tasking import receive_notification
from app.webapp.views import check_ref, is_superuser

from app.webapp.utils.iiif.annotation import (
    get_record_annotations,
)


@csrf_exempt
def receive_vectorization_notification(request):
    """
    Endpoint to receive a ZIP file containing SVG files and save them to the media directory.
    """
    response, status_code = receive_notification(request)
    return JsonResponse(response, status=status_code, safe=False)


@login_required
def show_crop_vectorization(
    request, img_file, coords, region_extraction_ref, canvas_nb
):
    # TODO check if it is used
    svg_filename = f"{jpg_to_none(img_file)}_{coords}.svg"
    svg_path = os.path.join(SVG_PATH, region_extraction_ref, svg_filename)

    if not os.path.exists(svg_path):
        print(f"File {svg_path} not found")

    with open(svg_path, "r", encoding="utf-8") as file:
        svg_content = file.read()

    return render(
        request,
        "crop_vecto.html",
        context={
            "img_file": img_file,
            "coords": coords,
            "svg_content": svg_content,
            "region_extraction": region_extraction_ref,
            "canvas_nb": canvas_nb,
        },
    )


@user_passes_test(is_superuser)
def smash_and_relaunch_vectorization(request, region_extraction_ref):
    """
    Delete the imgs in the API from the repo corresponding to doc_id + relaunch vectorization
    TODO rename and simplify
    """
    passed, region_extraction = check_ref(region_extraction_ref, "RegionExtraction")
    if not passed:
        return JsonResponse(region_extraction)

    if not region_extraction:
        return JsonResponse(
            {
                "response": f"No corresponding region extraction in the database for {region_extraction_ref}"
            },
            safe=False,
        )

    try:
        if delete_and_relaunch_request(region_extraction):
            return JsonResponse(
                {
                    "response": f"Successful smash + vectorization request for {region_extraction_ref}"
                },
                safe=False,
            )
        return JsonResponse(
            {
                "response": f"Failed to send smash + vectorization request for {region_extraction_ref}"
            },
            safe=False,
        )

    except Exception as e:
        error = (
            f"[send_vectorization] Couldn't send request for {region_extraction_ref}"
        )
        log(error, e)

        return JsonResponse({"response": error, "reason": e}, safe=False)


@login_required
def send_vectorization(request, region_extraction_ref):
    """
    To relaunch vectorization request in case the automatic process has failed
    """

    passed, regions = check_ref(region_extraction_ref, "RegionExtraction")
    if not passed:
        return JsonResponse(regions)

    if not regions:
        return JsonResponse(
            {
                "response": f"No corresponding region extraction in the database for {region_extraction_ref}"
            },
            safe=False,
        )

    try:
        if vectorization_request_for_one(regions):
            return JsonResponse(
                {
                    "response": f"Successful vectorization request for {region_extraction_ref}"
                },
                safe=False,
            )
        return JsonResponse(
            {
                "response": f"Failed to send vectorization request for {region_extraction_ref}"
            },
            safe=False,
        )

    except Exception as e:
        error = (
            f"[send_vectorization] Couldn't send request for {region_extraction_ref}"
        )
        log(error, e)

        return JsonResponse({"response": error, "reason": e}, safe=False)


@login_required
def show_vectorization(request, region_extraction_ref):
    # TODO check if it is used
    passed, region_extraction = check_ref(region_extraction_ref, "RegionExtraction")
    if not passed:
        return JsonResponse(region_extraction)

    _, all_regions = formatted_annotations(region_extraction)
    all_crops = [
        (canvas_nb, coord, img_file)
        for canvas_nb, coord, img_file in all_regions
        if coord
    ]

    paginator = Paginator(all_crops, 50)
    try:
        page_regions = paginator.page(request.GET.get("page"))
    except PageNotAnInteger:
        page_regions = paginator.page(1)
    except EmptyPage:
        page_regions = paginator.page(paginator.num_pages)

    return render(
        request,
        "show_vectorization.html",
        context={
            "region_extraction": region_extraction,
            "page_regions": page_regions,
            "all_crops": all_crops,
            "regions_ref": region_extraction_ref,
        },
    )


####ClaraDev


@login_required
def export_all_images_and_svgs(request, witness_id):
    witness = get_object_or_404(Witness, id=witness_id)
    regions_list = witness.get_region_extractions()
    return export_common_logic(regions_list)


@login_required
def export_regions_images_and_svgs(request, regions_id):
    regions = get_object_or_404(RegionExtraction, id=regions_id)
    return export_common_logic([regions])


def export_common_logic(regions_list):
    urls_list = set()
    path_list = set()

    for regions in regions_list:
        anno_regions = get_record_annotations(regions, as_json=True)

        try:
            r_ref = regions.get_ref()
            path_list.update(
                f"{r_ref}{file}" for file in get_files_in_dir(f"{SVG_PATH}/{r_ref}")
            )
        except ValueError:
            digit_ref = regions.get_ref().split("_anno")[0]
            path_list.update(get_files_with_prefix(SVG_PATH, digit_ref))
            # path_list.update(get_files_in_dir(SVG_PATH / digit_ref))

        for canvas_id, annos in anno_regions.items():
            for anno_data in annos.values():
                urls_list.add(anno_data.get("url"))

    return zip_images_and_files(urls_list, path_list)


@login_required
def export_selected_imgs_and_svgs(request):
    images_list = json.loads(request.POST.get("img_list"))
    urls_list = []
    paths_list = []
    for element in images_list:
        if is_url(element):
            urls_list.append(element)
        else:
            paths_list.append(element)
    return zip_images_and_files(urls_list, paths_list)


def get_vectorized_images(request, wid, rid=None):
    if rid is not None:
        q_regions = [get_object_or_404(RegionExtraction, id=rid)]
    else:
        witness = get_object_or_404(Witness, id=wid)
        q_regions = witness.get_region_extractions()

    try:
        v_imgs = set()
        for q_r in q_regions:
            try:
                r_ref = q_r.get_ref()
                v_imgs.update(
                    f"{r_ref}/{file}"
                    for file in get_files_in_dir(f"{SVG_PATH}/{r_ref}")
                    if file != "result.zip"
                )
            except ValueError:
                # if there is no folder named after regions_ref, try with digit_ref
                digit_ref = q_r.get_ref().split("_anno")[0]
                v_imgs.update(
                    file
                    for file in get_files_in_dir(SVG_PATH, digit_ref)
                    if not file.endswith("results.zip")
                )

        return JsonResponse(sorted(list(v_imgs)), safe=False)
    except Exception as e:
        return JsonResponse(
            {"error": f"Couldn't retrieve svg of regions #{rid}: {e}"},
            status=400,
        )


@user_passes_test(is_superuser)
def reset_regions_vectorization(request, rid=None):
    if rid:
        regions = get_object_or_404(RegionExtraction, id=rid)
        if reset_vectorization(regions):
            return JsonResponse(
                {"message": f"RegionExtraction #{rid} vectorization has been deleted"}
            )
        return JsonResponse(
            {"error": f"RegionExtraction #{rid} vectorization could not be deleted"}
        )

    all_regions = RegionExtraction.objects.all()
    deleted_vectorization = []
    for regions in all_regions:
        if reset_vectorization(regions):
            deleted_vectorization.append(regions.id)
    return JsonResponse(
        {
            "message": f"RegionExtraction {', '.join(map(str, deleted_vectorization))} has been deleted"
        }
    )
