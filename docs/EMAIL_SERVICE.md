# Email Service Documentation

## Overview

The AI Agent email service is based on the proven implementation from the reading_tracker project. It uses Gmail's SMTP server with App Passwords for secure authentication.

## How It Works

### Architecture

```
EmailService
    ├── Configuration (from Config object)
    ├── SMTP Connection (Gmail)
    ├── Message Composition (MIME)
    └── Error Handling
```

### Key Components

1. **Configuration Management**
   - Reads from `.env` file and `config.yaml`
   - Validates required settings
   - Provides helpful error messages

2. **SMTP Connection**
   - Uses Gmail SMTP server (smtp.gmail.com:587)
   - TLS encryption for security
   - App Password authentication

3. **Message Composition**
   - Supports HTML and plain text
   - Inline images (for logos, charts, etc.)
   - Professional formatting

## Setup Guide

### Step 1: Enable 2-Step Verification

Gmail App Passwords require 2-Step Verification to be enabled.

1. Go to https://myaccount.google.com/security
2. Find "2-Step Verification"
3. Click "Get Started" and follow the prompts
4. Complete the setup

### Step 2: Generate App Password

1. Go to https://myaccount.google.com/apppasswords
2. Sign in if prompted
3. Select "Mail" for the app
4. Select "Other" for the device
5. Enter "AI Agent" as the name
6. Click "Generate"
7. Copy the 16-character password (ignore spaces)

### Step 3: Configure Environment

Create or edit `.env` file in the project root:

```env
GMAIL_APP_PASSWORD="abcd efgh ijkl mnop"  # Your generated password
SENDER_EMAIL="your.email@gmail.com"
RECEIVER_EMAIL="your.email@gmail.com"  # Can be the same
```

**Important:** 
- Use the App Password, NOT your regular Gmail password
- The sender email must match the Gmail account that generated the App Password
- Receiver can be any email address

### Step 4: Test Configuration

```bash
ai-agent email test
```

This will:
1. Validate configuration
2. Connect to Gmail SMTP
3. Send a test email
4. Report success or provide troubleshooting steps

## Common Issues and Solutions

### Issue 1: Authentication Failed

**Error:** `SMTPAuthenticationError: (535, b'5.7.8 Username and Password not accepted')`

**Causes:**
- Wrong App Password
- Wrong sender email
- 2-Step Verification not enabled
- Using regular password instead of App Password

**Solutions:**
1. Verify SENDER_EMAIL matches the Gmail account
2. Generate a new App Password
3. Ensure 2-Step Verification is enabled
4. Copy the App Password exactly (spaces don't matter)

### Issue 2: Connection Timeout

**Error:** `TimeoutError` or `Connection refused`

**Causes:**
- Network connectivity issues
- Firewall blocking SMTP
- VPN interfering with connection

**Solutions:**
1. Check internet connection
2. Try disabling VPN temporarily
3. Check firewall settings for port 587
4. Try from a different network

### Issue 3: App Password Not Working

**Error:** Authentication fails even with correct password

**Causes:**
- App Password was revoked
- Account security settings changed
- Too many failed login attempts

**Solutions:**
1. Revoke old App Password
2. Generate a new App Password
3. Wait 10-15 minutes for changes to propagate
4. Try again

### Issue 4: Configuration Not Found

**Error:** `ValueError: SENDER_EMAIL not configured`

**Causes:**
- `.env` file doesn't exist
- `.env` file not in project root
- Environment variables not loaded

**Solutions:**
1. Create `.env` file from `.env.example`
2. Ensure `.env` is in project root directory
3. Check file permissions (must be readable)
4. Restart terminal/shell after creating `.env`

## Advanced Usage

### Sending Custom Emails

```python
from ai_agent.core.config import Config
from ai_agent.services.email_service import EmailService

# Initialize
config = Config()
email_service = EmailService(config)

# Send simple email
email_service.send_simple_email(
    subject="Hello from AI Agent",
    message="This is a test message."
)

# Send HTML email
html_content = """
<html>
    <body>
        <h1>Hello!</h1>
        <p>This is an <strong>HTML</strong> email.</p>
    </body>
</html>
"""

email_service.send_email(
    subject="HTML Email",
    html_content=html_content,
    plain_content="This is the plain text version."
)
```

### Including Images

```python
from pathlib import Path

# Prepare images
images = {
    "logo": (Path("assets/logo.png"), "image/png"),
    "chart": (Path("assets/chart.png"), "image/png"),
}

# HTML with image references
html_content = """
<html>
    <body>
        <img src="cid:logo" alt="Logo" />
        <h1>Report</h1>
        <img src="cid:chart" alt="Chart" />
    </body>
</html>
"""

email_service.send_email(
    subject="Report with Images",
    html_content=html_content,
    images=images
)
```

## Comparison with reading_tracker Implementation

The AI Agent email service is based on the reading_tracker implementation with these improvements:

### Similarities
- Same SMTP configuration (Gmail, port 587)
- Same authentication method (App Passwords)
- Same error handling patterns
- Same TLS encryption

### Improvements
1. **Better Configuration Management**
   - Centralized in Config class
   - Supports both .env and YAML
   - Easier to override settings

2. **Cleaner API**
   - Simpler method signatures
   - Better separation of concerns
   - More reusable

3. **Enhanced Error Messages**
   - More specific troubleshooting steps
   - Better validation
   - Clearer feedback

4. **Modular Design**
   - Can be used by any module
   - Not tied to specific use case
   - Easy to extend

## Debugging

### Enable Verbose Logging

Set environment variable:
```bash
export SMTP_DEBUG=1
ai-agent email test
```

### Check Configuration

```bash
ai-agent config show
```

Look for:
- Email section shows correct addresses
- SMTP server and port are correct
- Password is marked as "Set"

### Manual SMTP Test

Test SMTP connection directly:

```python
import smtplib
import os
from dotenv import load_dotenv

load_dotenv()

server = smtplib.SMTP('smtp.gmail.com', 587)
server.set_debuglevel(1)  # Enable debug output
server.starttls()
server.login(
    os.getenv('SENDER_EMAIL'),
    os.getenv('GMAIL_APP_PASSWORD')
)
print("Success!")
server.quit()
```

## Alternative Email Providers

While Gmail is the default, you can use other providers:

### Outlook/Office 365

```yaml
# config/config.yaml
email:
  smtp_server: smtp.office365.com
  smtp_port: 587
  sender_email: your.email@outlook.com
```

### Custom SMTP Server

```yaml
# config/config.yaml
email:
  smtp_server: mail.example.com
  smtp_port: 587
  sender_email: you@example.com
```

**Note:** Authentication method may vary by provider.

## Security Best Practices

1. **Never commit `.env` file**
   - Already in `.gitignore`
   - Contains sensitive credentials

2. **Use App Passwords**
   - Never use your main Gmail password
   - App Passwords can be revoked individually

3. **Rotate Passwords Regularly**
   - Generate new App Password every few months
   - Revoke old ones

4. **Limit Access**
   - Only share credentials with trusted systems
   - Use separate App Passwords for different applications

5. **Monitor Usage**
   - Check Gmail "Recent security activity"
   - Watch for unauthorized access

## Future Enhancements

Planned improvements:

- [ ] Support for attachments (PDF, CSV, etc.)
- [ ] Email templates system
- [ ] Batch email sending
- [ ] Email scheduling
- [ ] Alternative providers (SendGrid, Mailgun)
- [ ] HTML template engine integration
- [ ] Email tracking and analytics

## Support

If you're still having issues:

1. Check the [GETTING_STARTED.md](../GETTING_STARTED.md) guide
2. Review [GitHub Issues](https://github.com/bmbell23/AI_Agent/issues)
3. Compare with working reading_tracker implementation
4. Create a new issue with:
   - Error messages
   - Configuration (without passwords!)
   - Steps to reproduce

