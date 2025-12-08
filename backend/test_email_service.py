"""
Test script for email service.
Run this to verify email sending works before testing the full flow.

Usage:
    python test_email_service.py your-email@example.com
"""
import sys
import asyncio
from app.services.email_service import EmailService


async def test_email(recipient_email: str):
    """Test sending a confirmation email."""
    print(f"Testing email service...")
    print(f"Recipient: {recipient_email}")
    print("-" * 50)
    
    # Create email service
    email_service = EmailService()
    
    # Generate test token
    test_token = EmailService.generate_confirmation_token()
    print(f"Generated token: {test_token[:20]}...")
    
    # Send test email
    print(f"\nSending confirmation email...")
    success = email_service.send_confirmation_email(
        to_email=recipient_email,
        confirmation_token=test_token,
        base_url="http://localhost:5173"
    )
    
    if success:
        print("✅ Email sent successfully!")
        print(f"\nCheck your inbox at: {recipient_email}")
        print("The confirmation link will look like:")
        print(f"http://localhost:5173/confirm-email?token={test_token[:20]}...")
    else:
        print("❌ Failed to send email!")
        print("\nPossible issues:")
        print("1. Check Gmail credentials in email_service.py")
        print("2. Verify App Password is correct")
        print("3. Check internet connection")
        print("4. Check if 2FA is enabled on Gmail account")
    
    return success


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_email_service.py your-email@example.com")
        sys.exit(1)
    
    recipient = sys.argv[1]
    
    # Validate email format
    if "@" not in recipient or "." not in recipient:
        print("Error: Invalid email format")
        sys.exit(1)
    
    # Run test
    success = asyncio.run(test_email(recipient))
    
    sys.exit(0 if success else 1)
