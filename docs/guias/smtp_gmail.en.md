---
title: Gmail - App Password for SMTP
description: How to generate a Gmail app password to configure email sending
---

# Gmail: App Password for SMTP

Prerequisite for configuring email sending in ClassQuiz and other services.

---

## 1. Enable 2-step verification

Go to: [https://support.google.com/accounts/answer/185839](https://support.google.com/accounts/answer/185839)

Follow Google's instructions to enable two-step verification on your account.

!!! warning
    Without 2-step verification enabled, Google does not allow generating app passwords.

---

## 2. Generate an app password

Go to: [https://myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)

1. Enter a descriptive name (e.g.: `ClassQuiz SMTP`)
2. Click **Create**
3. Google generates a 16-character password in the format: `xxxx xxxx xxxx xxxx`
4. Copy and save the password — **it cannot be seen again**

---

## 3. Verify it works (optional)

Use the online test: [https://www.gmass.co/smtp-test](https://www.gmass.co/smtp-test)

| Field | Value |
|---|---|
| SMTP Server | `smtp.gmail.com` |
| Port | `587` |
| Username | your Gmail address |
| Password | the app password without spaces |

---

## SMTP settings for ClassQuiz

These are the values to use in `docker-compose.yml`:

```yaml
MAIL_PORT: "587"
MAIL_ADDRESS: "your_email@gmail.com"
MAIL_PASSWORD: "xxxx xxxx xxxx xxxx"   # With spaces
MAIL_USERNAME: "your_email@gmail.com"
MAIL_SERVER: "smtp.gmail.com"
```

---

## Quick test from Python

```python
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

smtp_server = 'smtp.gmail.com'
smtp_port = 587
username = 'your_email@gmail.com'
password = 'xxxx xxxx xxxx xxxx'  # App password
recipient = 'recipient@example.com'

email = MIMEMultipart()
email['From'] = username
email['To'] = recipient
email['Subject'] = 'SMTP Test'
email.attach(MIMEText('If you receive this, SMTP is working.', 'plain'))

with smtplib.SMTP(smtp_server, smtp_port) as srv:
    srv.starttls()
    srv.login(username, password)
    srv.sendmail(username, recipient, email.as_string())
    print("Email sent")
```
