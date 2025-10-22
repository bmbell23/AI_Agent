"""Email service for sending notifications and reports.

This implementation is based on the working email service from the reading_tracker project.
It uses Gmail SMTP with app passwords for authentication.
"""

import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import date

from ..core.config import Config


class EmailService:
    """Service for sending emails via Gmail SMTP."""

    def __init__(self, config: Config):
        """Initialize email service.
        
        Args:
            config: Global configuration object
        """
        self.config = config
        email_config = config.email_config
        
        self.sender_email = email_config.get("sender_email")
        self.receiver_email = email_config.get("receiver_email")
        self.smtp_server = email_config.get("smtp_server", "smtp.gmail.com")
        self.smtp_port = email_config.get("smtp_port", 587)
        self.password = email_config.get("password")
        
        # Validate configuration
        self._validate_config()
    
    def _validate_config(self) -> None:
        """Validate email configuration.
        
        Raises:
            ValueError: If required configuration is missing
        """
        if not self.sender_email:
            raise ValueError(
                "SENDER_EMAIL not configured. Set it in .env or config.yaml"
            )
        
        if not self.receiver_email:
            raise ValueError(
                "RECEIVER_EMAIL not configured. Set it in .env or config.yaml"
            )
        
        if not self.password:
            raise ValueError(
                "GMAIL_APP_PASSWORD not set in .env file. "
                "Generate one at: https://myaccount.google.com/apppasswords"
            )
    
    def send_email(
        self,
        subject: str,
        html_content: str,
        plain_content: Optional[str] = None,
        images: Optional[Dict[str, Tuple[Path, str]]] = None,
        to_email: Optional[str] = None,
    ) -> bool:
        """Send an email.
        
        Args:
            subject: Email subject
            html_content: HTML content of the email
            plain_content: Plain text content (optional, defaults to simple message)
            images: Dictionary of content_id -> (image_path, mime_type) for inline images
            to_email: Recipient email (defaults to configured receiver_email)
            
        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            # Create message
            msg = MIMEMultipart('related')
            msg['Subject'] = subject
            msg['From'] = f'"AI Agent" <{self.sender_email}>'
            msg['To'] = to_email or self.receiver_email
            
            # Create alternative part for text and HTML
            msg_alternative = MIMEMultipart('alternative')
            msg.attach(msg_alternative)
            
            # Add plain text version
            if plain_content is None:
                plain_content = "Please view this email in an HTML-capable email client."
            msg_alternative.attach(MIMEText(plain_content, 'plain'))
            
            # Add HTML version
            msg_alternative.attach(MIMEText(html_content, 'html'))
            
            # Attach images if provided
            if images:
                for content_id, (image_path, mime_type) in images.items():
                    if image_path.exists():
                        with open(image_path, 'rb') as img_file:
                            img = MIMEImage(img_file.read())
                            img.add_header('Content-ID', f'<{content_id}>')
                            img.add_header('Content-Disposition', 'inline')
                            msg.attach(img)
            
            # Send email using SMTP
            return self._send_via_smtp(msg)
        
        except Exception as e:
            print(f"Error preparing email: {str(e)}")
            return False
    
    def _send_via_smtp(self, msg: MIMEMultipart) -> bool:
        """Send email via SMTP.
        
        Args:
            msg: Prepared email message
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            print(f"Connecting to SMTP server {self.smtp_server}:{self.smtp_port}...")
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                print("Starting TLS encryption...")
                server.starttls()
                
                print(f"Authenticating as {self.sender_email}...")
                server.login(self.sender_email, self.password)
                
                print("Sending email...")
                server.send_message(msg)
                print("✓ Email sent successfully!")
                return True
        
        except smtplib.SMTPAuthenticationError as e:
            print(f"✗ Authentication failed: {e}")
            print("\nTroubleshooting steps:")
            print("1. Verify SENDER_EMAIL matches your Gmail account")
            print("2. Check that GMAIL_APP_PASSWORD is correct in .env")
            print("3. Ensure 2-Step Verification is enabled on your Google account")
            print("4. Generate a new App Password at: https://myaccount.google.com/apppasswords")
            return False
        
        except smtplib.SMTPException as e:
            print(f"✗ SMTP error: {e}")
            print("\nTroubleshooting steps:")
            print("1. Check your internet connection")
            print("2. Verify SMTP server and port settings")
            print("3. Try again in a few minutes")
            return False
        
        except Exception as e:
            print(f"✗ Unexpected error: {e}")
            return False
    
    def send_simple_email(
        self,
        subject: str,
        message: str,
        to_email: Optional[str] = None,
    ) -> bool:
        """Send a simple text email.
        
        Args:
            subject: Email subject
            message: Email message (will be converted to simple HTML)
            to_email: Recipient email (defaults to configured receiver_email)
            
        Returns:
            True if sent successfully, False otherwise
        """
        html_content = f"""
        <html>
            <body style="font-family: Arial, sans-serif; padding: 20px;">
                <div style="white-space: pre-wrap;">{message}</div>
            </body>
        </html>
        """
        
        return self.send_email(
            subject=subject,
            html_content=html_content,
            plain_content=message,
            to_email=to_email,
        )
    
    def test_connection(self) -> bool:
        """Test email configuration and connection.
        
        Returns:
            True if connection successful, False otherwise
        """
        print("Testing email configuration...")
        print(f"SMTP Server: {self.smtp_server}:{self.smtp_port}")
        print(f"Sender: {self.sender_email}")
        print(f"Receiver: {self.receiver_email}")
        print(f"Password: {'✓ Set' if self.password else '✗ Not set'}")
        print()
        
        return self.send_simple_email(
            subject=f"AI Agent Test Email - {date.today()}",
            message="This is a test email from AI Agent.\n\nIf you received this, your email configuration is working correctly!",
        )

