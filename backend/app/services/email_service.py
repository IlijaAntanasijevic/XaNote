"""
Email service for sending confirmation and notification emails.
"""
import smtplib
import secrets
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from datetime import datetime, timedelta
import logging

from app.config import get_settings

logger = logging.getLogger(__name__)


class EmailService:
    """Service for sending emails."""
    
    def __init__(self):
        """Initialize email service with Gmail SMTP settings."""
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
        self.sender_email = "ilija.webdev@gmail.com"
        self.sender_password = get_settings().email_password
    
    def send_email(self, to_email: str, subject: str, html_content: str) -> bool:
        """
        Send an email.
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            html_content: HTML content of the email
            
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = self.sender_email
            message["To"] = to_email
            
            # Add HTML content
            html_part = MIMEText(html_content, "html")
            message.attach(html_part)
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.sendmail(self.sender_email, to_email, message.as_string())
            
            logger.info(f"Email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {str(e)}")
            return False
    
    def send_confirmation_email(self, to_email: str, confirmation_token: str, base_url: str) -> bool:
        """
        Send email confirmation link.
        
        Args:
            to_email: User's email address
            confirmation_token: Unique confirmation token
            base_url: Base URL of the application
            
        Returns:
            bool: True if email sent successfully
        """
        confirmation_link = f"{base_url}/confirm-email?token={confirmation_token}"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                * {{
                    margin: 0;
                    padding: 0;
                    box-sizing: border-box;
                }}
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
                    line-height: 1.6;
                    background-color: #0a0a0a;
                    padding: 20px;
                }}
                .email-wrapper {{
                    max-width: 600px;
                    margin: 0 auto;
                    background-color: #141414;
                    border-radius: 12px;
                    overflow: hidden;
                    box-shadow: 0 10px 20px rgba(0, 0, 0, 0.6);
                    border: 1px solid #2a2a2a;
                }}
                .header {{
                    background: linear-gradient(135deg, #f03231 0%, #faa329 100%);
                    padding: 40px 30px;
                    text-align: center;
                }}
                .logo {{
                    font-size: 2.5rem;
                    font-weight: 700;
                    font-family: 'Caveat', 'Brush Script MT', cursive;
                    font-style: italic;
                    color: #ffffff;
                    text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
                    margin-bottom: 10px;
                }}
                .header-subtitle {{
                    color: #ffffff;
                    font-size: 1.1rem;
                    font-weight: 500;
                    opacity: 0.95;
                }}
                .content {{
                    padding: 40px 30px;
                    color: #ffffff;
                }}
                .content h2 {{
                    color: #faa329;
                    margin-bottom: 20px;
                    font-size: 1.5rem;
                }}
                .content p {{
                    color: #b0b0b0;
                    margin-bottom: 15px;
                    font-size: 1rem;
                }}
                .button-container {{
                    text-align: center;
                    margin: 35px 0;
                }}
                .button {{
                    display: inline-block;
                    padding: 16px 40px;
                    background-color: #FFA722;
                    color: #ffffff;
                    text-decoration: none;
                    border-radius: 8px;
                    font-weight: 600;
                    font-size: 1.1rem;
                    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.5);
                    transition: all 0.3s ease;
                }}
                .button:hover {{
                    background-color: #e89520;
                    box-shadow: 0 6px 12px rgba(0, 0, 0, 0.6);
                    transform: translateY(-2px);
                }}
                .link-box {{
                    background-color: #1e1e1e;
                    border: 1px solid #3a3a3a;
                    border-radius: 8px;
                    padding: 15px;
                    margin: 20px 0;
                    word-break: break-all;
                }}
                .link-text {{
                    color: #faa329;
                    font-size: 0.9rem;
                    font-family: monospace;
                }}
                .info-box {{
                    background-color: rgba(250, 163, 41, 0.1);
                    border-left: 4px solid #faa329;
                    padding: 15px;
                    margin: 25px 0;
                    border-radius: 4px;
                }}
                .info-box p {{
                    color: #ffffff;
                    margin: 0;
                    font-size: 0.95rem;
                }}
                .footer {{
                    background-color: #0a0a0a;
                    padding: 30px;
                    text-align: center;
                    border-top: 1px solid #2a2a2a;
                }}
                .footer p {{
                    color: #707070;
                    font-size: 0.85rem;
                    margin: 5px 0;
                }}
                .divider {{
                    height: 1px;
                    background: linear-gradient(90deg, transparent 0%, #3a3a3a 50%, transparent 100%);
                    margin: 25px 0;
                }}
            </style>
        </head>
        <body>
            <div class="email-wrapper">
                <div class="header">
                    <div class="logo">Workout Tracker</div>
                    <div class="header-subtitle">Your Fitness Journey Starts Here</div>
                </div>
                
                <div class="content">
                    <h2>Welcome! 🎉</h2>
                    <p>Thank you for joining Workout Tracker. We're excited to help you achieve your fitness goals!</p>
                    <p>To get started, please confirm your email address by clicking the button below:</p>
                    
                    <div class="button-container">
                        <a href="{confirmation_link}" class="button">Confirm Email Address</a>
                    </div>
                    
                    <div class="divider"></div>
                    
                    <p style="color: #b0b0b0; font-size: 0.9rem;">If the button doesn't work, copy and paste this link into your browser:</p>
                    <div class="link-box">
                        <div class="link-text">{confirmation_link}</div>
                    </div>
                    
                    <div class="info-box">
                        <p><strong>⏱️ This link expires in 24 hours</strong></p>
                    </div>
                </div>
                
                <div class="footer">
                    <p>If you didn't create an account, you can safely ignore this email.</p>
                    <p style="margin-top: 15px;">© 2024 Workout Tracker. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return self.send_email(
            to_email=to_email,
            subject="Confirm Your Email - Workout Tracker",
            html_content=html_content
        )
    
    def send_password_reset_email(self, to_email: str, reset_token: str, base_url: str) -> bool:
        """
        Send password reset link.
        
        Args:
            to_email: User's email address
            reset_token: Unique reset token
            base_url: Base URL of the application
            
        Returns:
            bool: True if email sent successfully
        """
        reset_link = f"{base_url}/reset-password?token={reset_token}"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                * {{
                    margin: 0;
                    padding: 0;
                    box-sizing: border-box;
                }}
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
                    line-height: 1.6;
                    background-color: #0a0a0a;
                    padding: 20px;
                }}
                .email-wrapper {{
                    max-width: 600px;
                    margin: 0 auto;
                    background-color: #141414;
                    border-radius: 12px;
                    overflow: hidden;
                    box-shadow: 0 10px 20px rgba(0, 0, 0, 0.6);
                    border: 1px solid #2a2a2a;
                }}
                .header {{
                    background: linear-gradient(135deg, #f03231 0%, #faa329 100%);
                    padding: 40px 30px;
                    text-align: center;
                }}
                .logo {{
                    font-size: 2.5rem;
                    font-weight: 700;
                    font-family: 'Caveat', 'Brush Script MT', cursive;
                    font-style: italic;
                    color: #ffffff;
                    text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
                    margin-bottom: 10px;
                }}
                .header-subtitle {{
                    color: #ffffff;
                    font-size: 1.1rem;
                    font-weight: 500;
                    opacity: 0.95;
                }}
                .content {{
                    padding: 40px 30px;
                    color: #ffffff;
                }}
                .content h2 {{
                    color: #faa329;
                    margin-bottom: 20px;
                    font-size: 1.5rem;
                }}
                .content p {{
                    color: #b0b0b0;
                    margin-bottom: 15px;
                    font-size: 1rem;
                }}
                .button-container {{
                    text-align: center;
                    margin: 35px 0;
                }}
                .button {{
                    display: inline-block;
                    padding: 16px 40px;
                    background-color: #FFA722;
                    color: #ffffff;
                    text-decoration: none;
                    border-radius: 8px;
                    font-weight: 600;
                    font-size: 1.1rem;
                    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.5);
                    transition: all 0.3s ease;
                }}
                .button:hover {{
                    background-color: #e89520;
                    box-shadow: 0 6px 12px rgba(0, 0, 0, 0.6);
                    transform: translateY(-2px);
                }}
                .link-box {{
                    background-color: #1e1e1e;
                    border: 1px solid #3a3a3a;
                    border-radius: 8px;
                    padding: 15px;
                    margin: 20px 0;
                    word-break: break-all;
                }}
                .link-text {{
                    color: #faa329;
                    font-size: 0.9rem;
                    font-family: monospace;
                }}
                .info-box {{
                    background-color: rgba(250, 163, 41, 0.1);
                    border-left: 4px solid #faa329;
                    padding: 15px;
                    margin: 25px 0;
                    border-radius: 4px;
                }}
                .info-box p {{
                    color: #ffffff;
                    margin: 0;
                    font-size: 0.95rem;
                }}
                .warning-box {{
                    background-color: rgba(239, 68, 68, 0.1);
                    border-left: 4px solid #ef4444;
                    padding: 15px;
                    margin: 25px 0;
                    border-radius: 4px;
                }}
                .warning-box p {{
                    color: #ffffff;
                    margin: 0;
                    font-size: 0.95rem;
                }}
                .footer {{
                    background-color: #0a0a0a;
                    padding: 30px;
                    text-align: center;
                    border-top: 1px solid #2a2a2a;
                }}
                .footer p {{
                    color: #707070;
                    font-size: 0.85rem;
                    margin: 5px 0;
                }}
                .divider {{
                    height: 1px;
                    background: linear-gradient(90deg, transparent 0%, #3a3a3a 50%, transparent 100%);
                    margin: 25px 0;
                }}
            </style>
        </head>
        <body>
            <div class="email-wrapper">
                <div class="header">
                    <div class="logo">Workout Tracker</div>
                    <div class="header-subtitle">Password Reset Request</div>
                </div>
                
                <div class="content">
                    <h2>Reset Your Password 🔐</h2>
                    <p>We received a request to reset your password for your Workout Tracker account.</p>
                    <p>Click the button below to create a new password:</p>
                    
                    <div class="button-container">
                        <a href="{reset_link}" class="button">Reset Password</a>
                    </div>
                    
                    <div class="divider"></div>
                    
                    <p style="color: #b0b0b0; font-size: 0.9rem;">If the button doesn't work, copy and paste this link into your browser:</p>
                    <div class="link-box">
                        <div class="link-text">{reset_link}</div>
                    </div>
                    
                    <div class="info-box">
                        <p><strong>⏱️ This link expires in 1 hour</strong></p>
                    </div>
                    
                    <div class="warning-box">
                        <p><strong>🚨 If you didn't request this reset, please ignore this email</strong></p>
                    </div>
                </div>
                
                <div class="footer">
                    <p>If you didn't request a password reset, you can safely ignore this email.</p>
                    <p>Your password will remain unchanged.</p>
                    <p style="margin-top: 15px;">© 2024 Workout Tracker. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return self.send_email(
            to_email=to_email,
            subject="Reset Your Password - Workout Tracker",
            html_content=html_content
        )

    @staticmethod
    def generate_confirmation_token() -> str:
        """
        Generate a secure random token for email confirmation.
        
        Returns:
            str: Random token
        """
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def generate_reset_token() -> str:
        """
        Generate a secure random token for password reset.
        
        Returns:
            str: Random token
        """
        return secrets.token_urlsafe(32)
