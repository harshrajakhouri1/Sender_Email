import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import time
import re
import uuid
import random
import os

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS

# --- FUNCTIONS ---

def send_individual_email(sender_email, sender_password, subject, body, recipient):
    """
    Sends a single email to an individual recipient.

    Args:
        sender_email (str): The email address of the sender.
        sender_password (str): The app password for the sender's email.
        subject (str): The subject line of the email.
        body (str): The body content of the email.
        recipient (str): The recipient's email address.
    """
    try:
        # Create the MIME object for the email.
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = recipient
        msg['Subject'] = subject
        
        # Add a unique Message-ID to help bypass spam filters and
        # make each email a distinct message.
        msg['Message-ID'] = str(uuid.uuid4())
        
        msg.attach(MIMEText(body, 'plain'))

        # Use Gmail's SMTP server as an example.
        SMTP_SERVER = "smtp.gmail.com"
        SMTP_PORT = 465

        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as server:
            server.login(sender_email, sender_password)
            
            print(f"Connecting to SMTP server and sending email to {recipient}...")
            server.sendmail(sender_email, recipient, msg.as_string())
            print(f"Email sent successfully to {recipient}!")

    except Exception as e:
        print(f"An error occurred while sending to {recipient}: {e}")

# --- FLASK BACKEND SERVER ---

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INDEX_PATH = os.path.join(BASE_DIR, "index.HTML")


@app.route("/", methods=["GET"])
def serve_index():
    """Serve the frontend UI."""
    return send_file(INDEX_PATH)


@app.route("/send-email", methods=["POST"])
def send_email_api():
    """HTTP endpoint to send emails to a list of recipients."""
    data = request.get_json(silent=True) or {}

    sender_email = (data.get("senderEmail") or "").replace('\xa0', ' ').strip()
    sender_password = (data.get("appPassword") or "").replace('\xa0', ' ').strip()
    recipients = data.get("recipients") or []
    subject = (data.get("subject") or "").replace('\xa0', ' ').strip()
    body = (data.get("body") or "").replace('\xa0', ' ').strip()

    # Basic validation
    if not sender_email or not sender_password or not subject or not body or not isinstance(recipients, list) or len(recipients) == 0:
        return jsonify({"message": "Missing or invalid fields. Ensure senderEmail, appPassword, subject, body, and a non-empty recipients array are provided."}), 400

    # Send emails sequentially (no artificial delay to keep API responsive)
    for recipient in recipients:
        send_individual_email(sender_email, sender_password, subject, body, recipient)

    return jsonify({"message": f"Successfully initiated sending to {len(recipients)} recipient(s)."}), 200


if __name__ == "__main__":
    # Run the Flask development server
    app.run(host="127.0.0.1", port=5000, debug=False)