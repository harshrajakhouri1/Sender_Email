import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import time
import re
import uuid
import random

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

# --- MAIN EXECUTION ---

if __name__ == "__main__":
    print("--- Welcome to the Email Sender Demo ---")
    
    # Get the sender's email and app password from the user.
    SENDER_EMAIL = input("Please enter your sender email address: ").replace('\xa0', ' ').strip()
    SENDER_PASSWORD = input("Please enter your app-specific password: ").replace('\xa0', ' ').strip()
    
    # Get the recipient email addresses from the user.
    recipient_string = input("Please enter recipient emails (separated by spaces or commas): ")
    
    # A more robust way to find emails is to use a regular expression.
    all_recipients = re.findall(r'\S+@\S+', recipient_string)
    
    if not all_recipients:
        print("No valid recipients found. Exiting.")
        exit()

    # Get the email subject and body from the user.
    email_subject = input("Please enter the email subject: ").replace('\xa0', ' ')
    
    print("\nPlease enter the email body. Press Ctrl+D (or Ctrl+Z on Windows) followed by Enter when you are done:")
    email_body_lines = []
    while True:
        try:
            line = input().replace('\xa0', ' ')
            email_body_lines.append(line)
        except EOFError:
            break
    email_body = "\n".join(email_body_lines)

    # Loop through each recipient and send an individual email.
    for i, recipient in enumerate(all_recipients):
        send_individual_email(SENDER_EMAIL, SENDER_PASSWORD, email_subject, email_body, recipient)
        
        # Pause for a random amount of time between sends to appear more human-like.
        if i < len(all_recipients) - 1:
            wait_time = random.randint(10, 20)
            print(f"Waiting for {wait_time} seconds before sending the next email...")
            time.sleep(wait_time)

    print("All emails have been sent individually.")