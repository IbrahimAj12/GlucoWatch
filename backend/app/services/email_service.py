import logging
from email.message import EmailMessage
import aiosmtplib

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

class EmailService:
    """Service for sending email notifications asynchronously."""

    async def send_critical_alert_email(self, patient_id: str, glucose_value: float, message: str) -> bool:
        """Sends an email for a critical alert."""
        if not settings.SMTP_PASSWORD:
            logger.warning("SMTP_PASSWORD is not set. Email alert to %s will not be sent.", settings.SMTP_USER)
            logger.info("Mock Email Content:\nSubject: CRITICAL ALERT: Patient %s\nBody: %s. Glucose is %.1f mg/dL", patient_id, message, glucose_value)
            return False

        email_message = EmailMessage()
        email_message["From"] = settings.SMTP_FROM_EMAIL
        email_message["To"] = settings.SMTP_USER # Send to the registered email
        email_message["Subject"] = f"CRITICAL ALERT: Patient {patient_id} Requires Attention"
        
        body = f"""
        <html>
            <body>
                <h2 style="color: #DC3545;">Critical Medical Alert</h2>
                <p><strong>Patient ID:</strong> {patient_id}</p>
                <p><strong>Current Glucose:</strong> {glucose_value:.1f} mg/dL</p>
                <p><strong>Details:</strong> {message}</p>
                <br>
                <p>Please log in to the CGM Platform immediately for more details.</p>
            </body>
        </html>
        """
        email_message.set_content("Please enable HTML to view this message.")
        email_message.add_alternative(body, subtype="html")

        try:
            await aiosmtplib.send(
                email_message,
                hostname=settings.SMTP_SERVER,
                port=settings.SMTP_PORT,
                username=settings.SMTP_USER,
                password=settings.SMTP_PASSWORD,
                start_tls=True,
                timeout=10
            )
            logger.info("Critical alert email sent successfully to %s", settings.SMTP_USER)
            return True
        except Exception as e:
            logger.error("Failed to send email alert: %s", str(e))
            return False

# Singleton instance
email_service = EmailService()
