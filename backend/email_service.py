
import os
import logging
import httpx

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("fixflow.email")


def send_email(
    recipient: str,
    subject: str,
    body: str,
) -> None:
    """Send a plain-text email through Google Apps Script."""

    script_url = os.getenv("GOOGLE_SCRIPT_URL")
    script_secret = os.getenv("GOOGLE_SCRIPT_SECRET")

    if not script_url or not script_secret:
        raise RuntimeError(
            "Google Apps Script email configuration is missing."
        )

    payload = {
        "secret": script_secret,
        "to": recipient,
        "subject": subject,
        "body": body,
    }

    try:
        with httpx.Client(
            timeout=30.0,
            follow_redirects=True,
        ) as client:

            response = client.post(
                script_url,
                json=payload,
            )

            response.raise_for_status()

            result = response.json()

            if not result.get("success"):
                raise RuntimeError(
                    result.get("message", "Email delivery failed.")
                )

            logger.info("Email sent successfully to %s", recipient)

    except Exception:
        logger.exception("Google Apps Script email delivery failed")
        raise


def send_invitation_email(
    recipient_email: str,
    recipient_name: str,
    company_name: str,
    invitation_token: str,
) -> None:
    """Send an invitation to join a company on FixFlow."""

    frontend_url = os.getenv(
        "FRONTEND_URL",
        "https://fixflow-frontend-isac.onrender.com",
    ).rstrip("/")

    invitation_url = (
        f"{frontend_url}/accept-invitation"
        f"?token={invitation_token}"
    )

    subject = f"Invitation to join {company_name} on FixFlow"

    body = f"""
Hello {recipient_name},

You have been invited to join {company_name} on FixFlow.

To accept your invitation, open the link below:

{invitation_url}

This invitation expires in 24 hours.

If you were not expecting this invitation, you can ignore this email.

Regards,
FixFlow Team
"""

    send_email(
        recipient=recipient_email,
        subject=subject,
        body=body,
    )
