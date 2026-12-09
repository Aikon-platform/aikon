import gzip
import json
import uuid
import requests

from django.urls import reverse
from django.contrib import messages
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

from app.config.settings import (
    APP_LANG,
    CONTACT_MAIL,
    APP_NAME,
    API_URL,
    ADDITIONAL_MODULES,
    DEBUG,
)

from app.webapp.models.document_set import DocumentSet
from app.webapp.models.region_set import RegionSet
from app.webapp.models.searchable_models import AbstractSearchableModel, json_encode
from app.webapp.models.utils.constants import (
    TRMT_STATUS,
    NO_USER,
    TASK_TYPE,
    LOCAL_TASKS,
)
from app.webapp.models.utils.functions import get_fieldname
from app.webapp.tasks import launch_task

from app.webapp.utils.logger import log
from app.webapp.utils.tasking import prepare_task_request, process_task_results


def get_name(fieldname, plural=False):
    fields = {
        "id": {"en": "Identification number", "fr": "Identifiant"},
        "status": {"en": "task status", "fr": "statut de la tâche"},
        "is_finished": {"en": "finished", "fr": "tâche achevée"},
        "requested_on": {"en": "requested on", "fr": "demandé le"},
        "requested_by": {"en": "requested by", "fr": "demandé par"},
        "task_type": {"en": "task type", "fr": "type de tâche"},
        "treated_objects": {"en": "treated objects", "fr": "objets traités"},
        "api_tracking_id": {"en": "API identification number", "fr": "Identifiant API"},
        "notify_email": {"en": "notify by email", "fr": "Notifier par email"},
    }
    return get_fieldname(fieldname, fields, plural)


class Treatment(AbstractSearchableModel):
    class Meta:
        verbose_name = get_name("Treatment")
        verbose_name_plural = get_name("Treatment", True)
        app_label = "webapp"

    def __str__(self, light=False):
        task = f"{self.task_type.__str__().replace('_', ' ').capitalize()}"
        if light:
            if self.json and "title" in self.json:
                return self.json["title"]
            return task

        if self.document_set:
            return f"{task} | {self.document_set.title}"

        if self.region_set:
            return f"{task} | {self.region_set.title}"
        # TODO add source url for import treatments
        return task

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    status = models.CharField(
        max_length=50,
        default="PENDING",
        choices=TRMT_STATUS,
    )
    is_finished = models.BooleanField(default=False, editable=False)

    requested_on = models.DateTimeField(auto_now_add=True, editable=False, null=True)
    requested_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, editable=False
    )
    notify_email = models.BooleanField(
        default=True,
        verbose_name=get_name("notify_email"),
        blank=True,
        help_text="Send an email when the task is finished"
        if APP_LANG == "en"
        else "Envoyer un email lorsque la tâche est terminée",
    )

    task_type = models.CharField(
        max_length=50,
        verbose_name=get_name("task_type"),
        blank=True,
        null=True,
        choices=TASK_TYPE,  # overriden in form.__init__()
    )

    document_set = models.ForeignKey(
        DocumentSet,
        related_name="treatments",  # to access all the treatments from DocumentSet
        verbose_name=get_name("DocumentSet"),
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
    )
    region_set = models.ForeignKey(
        RegionSet,
        related_name="treatments",  # to access all the treatments from RegionSet
        verbose_name=get_name("RegionSet"),
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
    )
    treated_objects = models.JSONField(blank=True, null=True)
    api_tracking_id = models.UUIDField(null=True, editable=False)
    api_parameters = models.JSONField(blank=True, null=True)
    info = models.TextField(blank=True, null=True)

    _internal_save = False

    def get_objects_name(self):
        # TODO display treated_objects instead of document_set/region_set ?
        if self.document_set:
            return self.document_set.document_names
        elif self.region_set:
            return self.region_set.region_names
        return []

    def get_objects(self):
        # TODO display treated_objects instead of document_set/region_set ?
        if self.document_set:
            return self.document_set.documents
        elif self.region_set:
            return self.region_set.regions
        return []

    def get_witnesses(self):
        if not self.document_set:
            return []
        # TODO display treated_objects instead of document_set ?
        return self.document_set.all_witnesses()

    def get_regions(self):
        if not self.region_set:
            return []
        # TODO display treated_objects instead of region_set ?
        return self.region_set.regions

    def get_cancel_url(self):
        return f"{API_URL}/{self.task_type}/{self.api_tracking_id}/cancel"

    def get_query_parameters(self):
        set_parameter = (
            f"document_set={self.document_set.id}"
            if self.document_set
            else f"region_set={self.region_set.id}"
            if self.region_set
            else None
        )
        if set_parameter:
            return ""
        return f"?{set_parameter}&task_type={self.task_type}&notify_email={self.notify_email}"

    def get_absolute_edit_url(self):
        return ""

    def get_absolute_view_url(self):
        return reverse("webapp:treatment_view", args=[self.id])

    def get_treated_url(self):
        urls = []
        if not self.document_set:
            return urls
        witnesses = self.document_set.all_witness_ids()
        urls.append(
            [
                reverse("webapp:witness_region_extraction_view", args=[wid])
                for wid in witnesses
            ]
        )
        #  TODO make variable used in svelte component and in overall app
        tabs = {
            "region_extraction": "page",
            "similarity": "similarity",
            "remap": "similarity",
            "vectorization": "vectorization",
        }

        if self.task_type in tabs.keys():
            urls = [f"{url}?tab={tabs[self.task_type]}" for url in urls]
        return urls

    def to_json(self, reindex=True, no_img=False):
        try:
            user = self.requested_by
            doc_set = self.document_set
            req_on = self.requested_on
            return json_encode(
                {
                    "id": self.id.__str__(),
                    "class": self.__class__.__name__,
                    "type": get_name("Treatment"),
                    "title": self.__str__(),
                    "updated_at": req_on.strftime("%Y-%m-%d %H:%M") if req_on else None,
                    "edit_url": self.get_absolute_edit_url(),
                    "view_url": self.get_absolute_view_url(),
                    "user": user.__str__() if user else NO_USER,
                    "user_id": user.id if user else 0,
                    "status": self.status,
                    "task_type": self.task_type,
                    "is_finished": self.is_finished,
                    "treated_objects": self.treated_objects,
                    "cancel_url": self.get_cancel_url(),
                    "query_parameters": self.get_query_parameters(),
                    "api_tracking_id": self.api_tracking_id,
                    "info": self.info or "",
                    "selection": {
                        "id": doc_set.id if doc_set else None,
                        "type": "Treatment",
                        "title": self.__str__(),
                        "selected": doc_set.get_document_metadata()
                        if doc_set
                        else None,
                    },
                }
            )
        except Exception as e:
            log(f"[treatment_to_json] Error", e)
            return None

    def save(self, *args, **kwargs):
        if not self._internal_save:
            self._internal_save = True

            user = kwargs.pop("user", None)
            if not self.requested_by and user:
                self.requested_by = user

            if self.document_set:
                self.treated_objects = {
                    "witnesses": {
                        "total": len(self.document_set.wit_ids or []),
                        "ids": self.document_set.wit_ids or None,
                    },
                    "series": {
                        "total": len(self.document_set.ser_ids or []),
                        "ids": self.document_set.ser_ids or None,
                    },
                    "works": {
                        "total": len(self.document_set.work_ids or []),
                        "ids": self.document_set.work_ids or None,
                    },
                    "digitizations": {
                        "total": len(self.document_set.digit_ids or []),
                        "ids": self.document_set.digit_ids or None,
                    },
                }

            elif self.region_set:
                self.treated_objects = {
                    "regions": {
                        "total": len(self.region_set.region_ids or []),
                        "ids": self.region_set.region_ids or None,
                    }
                }

            elif self.task_type != "import":
                log(f"[treatment_save] No set for treatment {self.id}, aborting.")
                self.status = "ERROR"
            super().save(*args, **kwargs)
            return

        super().save(*args, **kwargs)

    def start_task(self, witnesses):
        """Start the task"""
        if self.task_type not in ADDITIONAL_MODULES + LOCAL_TASKS:
            log(f"[start_task] Uninstalled module: {self.task_type}")
            return

        try:
            parameters = prepare_task_request(
                self.task_type, witnesses, self.id, self.api_parameters
            )
        except (ImportError, AttributeError) as e:
            self.on_task_error(
                {
                    "error": "[start_task] Module loading error.",
                    "notify": self.notify_email,
                },
                exception=e,
            )
            self.save()
            return

        if "message" in parameters:
            # means that the results are already existing
            self.on_task_success(
                {"notify": self.notify_email, "message": parameters["message"]}
            )
            self.save()
            return

        url = f"{API_URL}/{self.task_type}/start"

        api_query = requests.post(
            url,
            data=gzip.compress(json.dumps(parameters).encode()),
            headers={
                "Content-Type": "application/octet-stream",
                "Content-Encoding": "gzip",
            },
        )

        try:
            api_query.raise_for_status()
            if (
                api_query.status_code != 200
                or api_query.headers.get("Content-Type") != "application/json"
            ):
                raise ValueError(f"Unexpected response: {api_query.text}")

            api_response = api_query.json()

            self.api_tracking_id = api_response["tracking_id"]
            self.status = "STARTED"

            log(f"[start_task] Task {self.task_type} started: {api_response}")

        except (requests.RequestException, ValueError, KeyError) as e:
            log(
                {
                    "source": "[start_task]",
                    "error_message": f"{self.task_type} request failed with status: {api_query.status_code}",
                    "request_info": {
                        "method": "POST",
                        "url": url,
                        "payload": parameters,
                    },
                    "response_info": {"text": api_query.text},
                },
                exception=e,
            )
            self.on_task_error(
                {"error": "API error when starting task.", "notify": self.notify_email}
            )

        self.save()

    def process_results(self, data, completed=True):
        # NOTE: each notification sends a batch of results, so we need to all `process_task_results` even when completed=False
        try:
            process_task_results(self.task_type, data, completed)
            # TODO add status "PROCESSING" and change status after results are processed
            # self.status = "PROCESSING RESULTS"
            # self.save()
        except (ImportError, AttributeError, Exception) as e:
            self.on_task_error(
                {
                    "error": "[process_results] Error processing task result.",
                    "notify": self.notify_email,
                },
                exception=e,
                completed=completed,
            )
        else:
            if completed:
                self.on_task_success(
                    {
                        "notify": self.notify_email,
                        "message": data.get("message"),
                    }
                )
                return
            # else:
            #     self.status = "IN PROGRESS"
            #     self.save()

    def on_task_success(self, data, request=None):
        """
        Handle the end of the task
        """
        self.terminate_task(
            "SUCCESS", message=data.get("message"), notify=data.get("notify")
        )

        if request:
            flash_msg = (
                f"The requested task was completed.\n{data.get('message', '')}"
                if APP_LANG == "en"
                else f"La tâche demandée a été complétée.\n{data.get('message', '')}"
            )
            messages.warning(request, flash_msg)

    def on_task_error(
        self, data, request=None, exception: Exception = None, completed=True
    ):
        """
        Handle the end of the task
        """
        err = data.get("error", "Unknown error")
        log(
            f"[on_task_error] Task #{self.id} failed because of:\n{err}\n\nPayload",
            exception=exception,
        )
        log(data, msg_type="error", compact=True, with_time=False)

        if completed:
            self.terminate_task(
                "ERROR",
                error=err,
                notify=data.get("notify"),
            )

        if request:
            flash_msg = (
                f"The requested task encountered an error during execution." f"\n{err}"
                if APP_LANG == "en"
                else f"La tâche demandée a rencontré une erreur lors de son exécution."
                f"\n{err}"
            )
            messages.warning(request, flash_msg)

    def terminate_task(self, status="SUCCESS", error=None, message=None, notify=True):
        """
        Called when the task is finished
        """
        self.status = status
        self.is_finished = True
        if error or message:
            self.info = f"{error or message}"

        self.save()

        if notify and self.notify_email:
            msg = f"\n\nMessage: {error or message}." if (error or message) else ""
            email = (
                f"Dear {APP_NAME.upper()} user,\n\n"
                f"The {self.task_type} task (#{self.id}) you requested on the {APP_NAME.upper()} platform "
                f"was completed with the status {self.status}.{msg}"
                f"\n\nBest,\nthe {APP_NAME.upper()} team."
            )
            try:
                send_mail(
                    f"[{APP_NAME.upper()} {self.task_type}] Task {self.status.lower()}",
                    email,
                    CONTACT_MAIL,
                    [self.requested_by.email],
                    fail_silently=False,
                )
            except Exception as e:
                if not DEBUG:
                    log(
                        f"[treatment_email] Unable to send confirmation email for {self.requested_by.email}\n\n{email}",
                        e,
                    )

    def receive_notification(self, event, data):
        """
        Called by the API when tasks events happen
        """
        if event == "STARTED":
            self.status = "IN PROGRESS"
            self.save()
            return True
        elif event == "PROGRESS":
            self.process_results(data, completed=False)
        elif event == "SUCCESS":
            # process_results@completed=True triggers task_success/task_error when achieved
            self.process_results(data, completed=True)
        elif event == "ERROR":
            is_finished = data.get("completed", True)
            self.on_task_error(
                {
                    "notify": self.notify_email,
                    "error": data.get("message"),
                },
                completed=is_finished,
            )
        return True


@receiver(post_save, sender=Treatment)
def treatment_post_save(sender, instance, created, **kwargs):
    """
    start a celery task using `Treatment.start_task`.

    :param sender: the Treatment class
    :param instance: the treatment object (an instance of Treatment)
    :param created: wether the treatment was created (saved to the database), not updated
    """
    if created:
        launch_task.delay(instance)
