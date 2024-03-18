from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags


def send(subject: str, template_name: str, context: dict, recipient: str) -> None:
    html_message = render_to_string(template_name, context)
    plain_message = strip_tags(html_message)

    send_mail(
        subject,
        plain_message,
        settings.EMAIL_HOST_USER,
        [recipient],
        html_message=html_message,
        fail_silently=False,
    )


def send_with_attachments(
    subject: str,
    template_name: str,
    context: dict,
    recipient: list,
    attachments,
) -> None:
    html_message = render_to_string(template_name, context)
    plain_message = strip_tags(html_message)

    message = EmailMultiAlternatives(
        subject=subject,
        body=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[recipient],
    )
    message.mixed_subtype = "related"
    message.attach_alternative(html_message, "text/html")

    for attachment in attachments:
        message.attach(*attachment)

    message.send(fail_silently=False)
