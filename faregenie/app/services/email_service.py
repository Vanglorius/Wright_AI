"""Email service for notifications and verification."""

import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import aiosmtplib

from faregenie.app.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """Async email sending service."""

    def __init__(self) -> None:
        self.host = settings.smtp_host
        self.port = settings.smtp_port
        self.user = settings.smtp_user
        self.password = settings.smtp_password
        self.from_addr = settings.email_from

    async def send_email(
        self,
        to_email: str,
        subject: str,
        html_body: str,
        text_body: str | None = None,
    ) -> bool:
        """Send an email asynchronously.

        Returns True if sent successfully, False otherwise.
        """
        message = MIMEMultipart("alternative")
        message["From"] = self.from_addr
        message["To"] = to_email
        message["Subject"] = subject

        if text_body:
            message.attach(MIMEText(text_body, "plain"))
        message.attach(MIMEText(html_body, "html"))

        try:
            await aiosmtplib.send(
                message,
                hostname=self.host,
                port=self.port,
                username=self.user,
                password=self.password,
                use_tls=False,
                start_tls=True,
            )
            logger.info(f"Email sent to {to_email}: {subject}")
            return True
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {e}")
            return False

    async def send_verification_email(self, to_email: str, verification_url: str) -> bool:
        """Send email verification link."""
        html = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h1 style="color: #6366f1;">Welcome to FareGenie</h1>
            <p>Please verify your email address to start finding the best flight deals.</p>
            <a href="{verification_url}"
               style="display: inline-block; background: #6366f1; color: white;
                      padding: 12px 24px; text-decoration: none; border-radius: 6px;
                      margin: 16px 0;">
                Verify Email
            </a>
            <p style="color: #666; font-size: 14px;">
                If the button doesn't work, copy this link:<br>
                {verification_url}
            </p>
        </div>
        """
        return await self.send_email(to_email, "Verify your FareGenie email", html)

    async def send_price_drop_alert(
        self,
        to_email: str,
        origin: str,
        destination: str,
        old_price: float,
        new_price: float,
        savings_pct: float,
    ) -> bool:
        """Send price drop notification."""
        html = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h1 style="color: #6366f1;">Price Drop Alert!</h1>
            <h2>{origin} → {destination}</h2>
            <div style="background: #f0fdf4; border: 1px solid #bbf7d0; padding: 16px;
                        border-radius: 8px; margin: 16px 0;">
                <p style="font-size: 24px; color: #16a34a; margin: 0;">
                    ${new_price:.2f} <span style="font-size: 14px; color: #666;">
                    (was ${old_price:.2f})</span>
                </p>
                <p style="color: #16a34a; font-weight: bold;">
                    Save {savings_pct:.1f}% — ${old_price - new_price:.2f} less!
                </p>
            </div>
            <p>Log in to FareGenie to book at this price before it changes.</p>
        </div>
        """
        subject = f"Price drop! {origin}→{destination} now ${new_price:.0f} (-{savings_pct:.0f}%)"
        return await self.send_email(to_email, subject, html)


email_service = EmailService()
