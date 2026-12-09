import json

from django.http import JsonResponse
from django.shortcuts import redirect

from app.webapp.models.document_set import DocumentSet
from app.webapp.models.region_set import RegionSet
from app.webapp.utils.tasking import create_doc_set, create_region_set
from app.webapp.utils.functions import string_to_color
from app.webapp.tasks import generate_all_json, regenerate_witness_json
from webapp.utils.logger import log


# TODO ORGANISE THESE VIEWS BETTER


def json_regeneration(request):
    task = generate_all_json.delay()
    return JsonResponse(
        {"message": "JSON regeneration task started", "task_id": str(task.id)}
    )


def witness_json_regeneration(request, wid):
    try:
        task = regenerate_witness_json.delay(wid)
    except Exception as e:
        log(f"[witness_json_regeneration] failed for #{wid}", e)
        return JsonResponse({"error": str(e)})
    return JsonResponse(
        {"message": "Witness JSON regeneration task started", "task_id": str(task.id)}
    )


def get_document_set_info(request, dsid=None):
    if dsid is None:
        return JsonResponse({"error": "No document set id provided"}, status=400)

    try:
        ds = DocumentSet.objects.get(id=dsid)
    except DocumentSet.DoesNotExist:
        return JsonResponse(
            {"error": f"Document set #{dsid} does not exist"}, status=404
        )

    witnesses = ds.all_witnesses()
    result = {"Witness": {}, "Series": {}, "Digitization": {}}

    def update_date_range(target, min_date, max_date):
        if min_date is not None:
            if target["min_date"] is None or min_date < target["min_date"]:
                target["min_date"] = min_date
        if max_date is not None:
            if target["max_date"] is None or max_date > target["max_date"]:
                target["max_date"] = max_date

    for witness in witnesses:
        digits = witness.get_digits()
        series = witness.series
        wit_title = witness.__str__()
        min_date, max_date = witness.get_dates()
        digit_ids = [d.id for d in digits]
        series_id = series.id if series is not None else None
        wit_color = string_to_color(f"wit{witness.id}")

        result["Witness"][witness.id] = {
            # **(witness.json or {}),
            "id": witness.id,
            "color": wit_color,
            "title": wit_title,
            "min_date": min_date,
            "max_date": max_date,
            "digitization_id": digit_ids,
            "series_id": series_id,
        }

        for digit in digits:
            metadata = digit.json or {}
            result["Digitization"][digit.id] = {
                "id": digit.id,
                "color": wit_color,
                "title": f"{wit_title} ({digit.get_digit_type()} #{digit.id})",
                "witness_id": witness.id,
                "series_id": series_id,
                "min_date": min_date,
                "max_date": max_date,
                # additional data needed
                "zeros": metadata.get("zeros", 4),
                "img_nb": metadata.get("img_nb", 0),
                "url": metadata.get("url", digit.get_manifest_url()),
                "ref": metadata.get("ref", digit.get_ref()),
            }

        if not series:
            continue

        if series_id not in result["Series"]:
            result["Series"][series_id] = {
                # **(series.json or {}),
                "id": series_id,
                "color": string_to_color(f"ser{series_id}"),
                "title": series.__str__(),
                "min_date": min_date,
                "max_date": max_date,
                "witness_ids": [witness.id],
                "digitization_ids": digit_ids,
            }
        else:
            entry = result["Series"][series_id]
            update_date_range(entry, min_date, max_date)
            entry["witness_ids"].append(witness.id)
            entry["digitization_ids"].extend(
                d for d in digit_ids if d not in entry["digitization_ids"]
            )

    # Sort each entity group by min_date (None last)
    def sort_key(item):
        d = item[1]["min_date"]
        return (d is None, d or 0)

    for key in result:
        result[key] = dict(sorted(result[key].items(), key=sort_key))

    return JsonResponse(result)


def save_document_set(request, dsid=None):
    """
    Endpoint used to create/update a document set
    """
    if request.method == "POST":
        try:
            data = json.loads(request.body.decode("utf-8"))

            selection = data.get("selection", [])
            set_name = data.get("title", None)
            witness_ids = data.get("Witness", [])
            series_ids = data.get("Series", [])
            work_ids = data.get("Work", [])
            shared_with = data.get("User", [])
            is_public = data.get("is_public", False)

            if len(witness_ids) + len(series_ids) + len(work_ids) == 0:
                return JsonResponse(
                    {"error": "No documents to save in the set"}, status=400
                )

            try:
                keep_title = False
                if dsid:
                    ds = DocumentSet.objects.get(id=dsid)
                    ds.wit_ids = witness_ids
                    ds.ser_ids = series_ids
                    ds.work_ids = work_ids
                    ds.shared_with = shared_with
                    ds.is_public = is_public
                else:
                    ds, is_new = create_doc_set(
                        {
                            "wit_ids": witness_ids,
                            "ser_ids": series_ids,
                            "work_ids": work_ids,
                        },
                        user=request.user,
                        shared_with=shared_with,
                        is_public=is_public,
                    )
                    keep_title = not is_new

                ds.selection = selection
                title = ds.title if keep_title else set_name
                ds.title = f"{title} #{ds.id}" if "#" not in title else title

                ds.save()

            except Exception as e:
                return JsonResponse(
                    {"error": f"Failed to save document set: {e}"}, status=500
                )
            return JsonResponse(
                {
                    "message": "Document set saved successfully",
                    "document_set_id": ds.id,
                    "document_set_title": ds.title,
                }
            )
        except Exception as e:
            return JsonResponse(
                {"message": f"Error saving score files: {e}"}, status=500
            )
    return JsonResponse({"message": "Invalid request"}, status=400)


def get_region_set_info(request, rsid=None):
    if rsid is None:
        return JsonResponse({"error": "No region set id provided"}, status=400)

    try:
        rs = RegionSet.objects.get(id=rsid)
    except RegionSet.DoesNotExist:
        return JsonResponse({"error": f"Region set #{rsid} does not exist"}, status=404)
    # TODO RegionSet voir quoi retourner
    return


def save_region_set(request, rsid=None):
    """
    Endpoint used to create/update a region set
    """
    if request.method == "POST":
        try:
            data = json.loads(request.body.decode("utf-8"))
            print(data.get("selection", []))
            print(data.get("RegionExtraction", []))

            selection = data.get("selection", [])
            set_name = data.get("title", None)
            region_ids = data.get("RegionExtraction", [])
            shared_with = data.get("User", [])
            is_public = data.get("is_public", False)

            if len(region_ids) == 0:
                return JsonResponse(
                    {"error": "No regions to save in the set"}, status=400
                )

            try:
                keep_title = False
                if rsid:
                    rs = RegionSet.objects.get(id=rsid)
                    rs.region_ids = region_ids
                    rs.shared_with = shared_with
                    rs.is_public = is_public
                else:
                    rs, is_new = create_region_set(
                        {
                            "region_ids": region_ids,
                        },
                        user=request.user,
                        shared_with=shared_with,
                        is_public=is_public,
                    )
                    keep_title = not is_new

                rs.selection = selection
                title = rs.title if keep_title else set_name
                rs.title = f"{title} #{rs.id}" if "#" not in title else title

                rs.save()

            except Exception as e:
                return JsonResponse(
                    {"error": f"Failed to save region set: {e}"}, status=500
                )
            return JsonResponse(
                {
                    "message": "Region set saved successfully",
                    "region_set_id": rs.id,
                    "region_set_title": rs.title,
                }
            )
        except Exception as e:
            return JsonResponse({"message": f"Error: {e}"}, status=500)
    return JsonResponse({"message": "Invalid request"}, status=400)


def duplicate_document_set(request, dsid: int):
    if request.method != "POST":
        return JsonResponse({"message": "Invalid method"}, status=405)
    try:
        ds = DocumentSet.objects.get(pk=dsid)
        ds = ds.duplicate()
        return JsonResponse(
            {
                "message": "Document set dupliacted successfully",
                "document_set_id": ds.id,
                "document_set_title": ds.title,
            }
        )
    except (DocumentSet.DoesNotExist, DocumentSet.MultipleObjectsReturned):
        return JsonResponse(
            {"message": f"No docment set with ID '{dsid}' found"}, status=404
        )
    except Exception as e:
        return JsonResponse(
            {"message": f"Error duplicating document set #{dsid}: {e}"}, status=500
        )
