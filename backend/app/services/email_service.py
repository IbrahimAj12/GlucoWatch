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
        email_message["Subject"] = f"🚨 CRITICAL ALERT: Patient {patient_id} Requires Attention"
        
        # Determine alert color based on glucose level
        if glucose_value < 70:
            alert_color = "#3B82F6"  # Blue for hypo
            alert_type = "Hypoglycemia"
            alert_icon = "⬇️"
            zone_label = "LOW"
        else:
            alert_color = "#EF4444"  # Red for hyper
            alert_type = "Hyperglycemia"
            alert_icon = "⬆️"
            zone_label = "HIGH"

        body = f"""
        <html>
            <body style="margin: 0; padding: 0; font-family: 'Segoe UI', Arial, sans-serif; background-color: #0F172A;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <!-- Header -->
                    <div style="background: linear-gradient(135deg, {alert_color}, {alert_color}CC); border-radius: 12px 12px 0 0; padding: 24px; text-align: center;">
                        <h1 style="color: white; margin: 0; font-size: 20px; letter-spacing: 0.5px;">
                            {alert_icon} GlucoWatch Critical Alert
                        </h1>
                    </div>
                    
                    <!-- Body -->
                    <div style="background-color: #1E293B; padding: 32px; border-radius: 0 0 12px 12px;">
                        <!-- Glucose Reading -->
                        <div style="text-align: center; margin-bottom: 24px;">
                            <div style="font-size: 56px; font-weight: 900; color: {alert_color}; line-height: 1;">
                                {glucose_value:.1f}
                            </div>
                            <div style="font-size: 14px; color: #94A3B8; margin-top: 4px;">mg/dL</div>
                            <div style="display: inline-block; margin-top: 8px; padding: 4px 16px; border-radius: 20px; font-size: 11px; font-weight: 700; letter-spacing: 1px; color: white; background-color: {alert_color};">
                                {zone_label}
                            </div>
                        </div>
                        
                        <!-- Details -->
                        <div style="background-color: #0F172A; border-radius: 8px; padding: 16px; margin-bottom: 20px;">
                            <table style="width: 100%; border-collapse: collapse;">
                                <tr>
                                    <td style="padding: 8px 0; color: #64748B; font-size: 13px;">Patient ID</td>
                                    <td style="padding: 8px 0; color: #E2E8F0; font-size: 13px; text-align: right; font-weight: 600;">{patient_id}</td>
                                </tr>
                                <tr>
                                    <td style="padding: 8px 0; color: #64748B; font-size: 13px; border-top: 1px solid #1E293B;">Alert Type</td>
                                    <td style="padding: 8px 0; color: {alert_color}; font-size: 13px; text-align: right; font-weight: 600; border-top: 1px solid #1E293B;">{alert_type}</td>
                                </tr>
                                <tr>
                                    <td style="padding: 8px 0; color: #64748B; font-size: 13px; border-top: 1px solid #1E293B;">Details</td>
                                    <td style="padding: 8px 0; color: #E2E8F0; font-size: 13px; text-align: right; border-top: 1px solid #1E293B;">{message}</td>
                                </tr>
                            </table>
                        </div>
                        
                        <!-- CTA -->
                        <div style="text-align: center; margin-top: 24px;">
                            <a href="http://localhost:8501/patient" style="display: inline-block; padding: 12px 32px; background-color: {alert_color}; color: white; text-decoration: none; border-radius: 8px; font-weight: 600; font-size: 14px;">
                                View Dashboard →
                            </a>
                        </div>
                        
                        <!-- Footer -->
                        <div style="text-align: center; margin-top: 24px; padding-top: 16px; border-top: 1px solid #334155;">
                            <p style="color: #475569; font-size: 11px; margin: 0;">
                                This is an automated alert from GlucoWatch CGM Platform.<br>
                                Please do not reply to this email.
                            </p>
                        </div>
                    </div>
                </div>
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
