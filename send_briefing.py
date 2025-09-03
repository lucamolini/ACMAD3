from datetime import datetime
from zoneinfo import ZoneInfo
import os
import requests
import smtplib, ssl
from email.message import EmailMessage

def main():
    # Invia solo se adesso in Europa/Roma è mezzogiorno
    now_rome = datetime.now(ZoneInfo("Europe/Rome"))
    if now_rome.hour != 12:
        print(f"Non è mezzogiorno a Europe/Rome (ora attuale: {now_rome.isoformat()}). Esco senza inviare.")
        return

    url = os.getenv("PDF_URL", "http://sgbd.acmad.org:8080/thredds/fileServer/FIT/BRIEFING/Continental_Hazard_Outlook.pdf")
    resp = requests.get(url, timeout=60)
    resp.raise_for_status()
    pdf_bytes = resp.content
    filename = f"Continental_Hazard_Outlook_{now_rome.strftime('%Y-%m-%d')}.pdf"

    msg = EmailMessage()
    from_email = os.environ["FROM_EMAIL"]
    to_email = os.getenv("TO_EMAIL", "luca.molini@cimafoundation.org")
    subject = os.getenv("EMAIL_SUBJECT", "Continental Hazard Outlook")
    body = os.getenv("EMAIL_BODY", f"Automazione: briefing del {now_rome.strftime('%Y-%m-%d')} (Europe/Rome).")

    msg["From"] = from_email
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(body)
    msg.add_attachment(pdf_bytes, maintype="application", subtype="pdf", filename=filename)

    smtp_host = os.environ["SMTP_HOST"]
    smtp_port = int(os.getenv("SMTP_PORT", "465"))
    smtp_user = os.environ["SMTP_USER"]
    smtp_pass = os.environ["SMTP_PASS"]

    context = ssl.create_default_context()
    if smtp_port == 465:
        with smtplib.SMTP_SSL(smtp_host, smtp_port, context=context) as s:
            s.login(smtp_user, smtp_pass)
            s.send_message(msg)
    else:
        with smtplib.SMTP(smtp_host, smtp_port) as s:
            s.starttls(context=context)
            s.login(smtp_user, smtp_pass)
            s.send_message(msg)

    print(f"Email inviata a {to_email} con allegato {filename}.")

if __name__ == "__main__":
    main()
