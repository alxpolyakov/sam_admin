import base64

from celery import shared_task

from sam_masters.mail_sender import send_with_attachments


@shared_task
def send_order_to_supplier(order_id, attachment, recipient):
    title = f"Заявка №{order_id} от SAM Masters"

    send_with_attachments(
        title,
        "emails/order_to_supplier.html",
        {"title": title},
        recipient,
        [
            (f"order-{order_id}.xlsx", base64.b64decode(attachment), "application/vnd.ms-excel"),
        ]
    )
