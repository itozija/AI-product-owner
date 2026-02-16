#!/usr/bin/env python3
"""
Product Owner Monitor with REAL Gmail Email
"""
import json
import subprocess
import sys
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Gmail SMTP settings
GMAIL_USER = "YOUR_EMAIL@gmail.com"
GMAIL_APP_PASSWORD = "YOUR_16_CHAR_APP_PASSWORD"  # Replace with your 16-char app password
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

def send_real_email(subject, message):
    """Send real email via Gmail SMTP"""
    try:
        # Create email
        msg = MIMEMultipart()
        msg['From'] = GMAIL_USER
        msg['To'] = GMAIL_USER  # Send to yourself
        msg['Subject'] = f"Product Owner AI: {subject}"
        
        # Add body
        msg.attach(MIMEText(message, 'plain'))
        
        # Send via Gmail SMTP
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(GMAIL_USER, GMAIL_APP_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        print(f"📧 Email sent successfully: {subject}")
        return True
        
    except Exception as e:
        print(f"❌ Email failed: {e}")
        print(f"📧 Email preview instead:")
        print(f"Subject: Product Owner AI: {subject}")
        print(f"Body: {message}")
        return False

def send_macos_notification(title, message):
    """Send macOS notification"""
    try:
        subprocess.run([
            'osascript', '-e', 
            f'display notification "{message}" with title "{title}"'
        ], check=True)
        print(f"📱 Notification sent: {title}")
        return True
    except Exception as e:
        print(f"❌ Notification failed: {e}")
        return False

def main():
    repos = sys.argv[1] if len(sys.argv) > 1 else "username/repo2"
    
    for repo in repos.split(','):
        try:
            result = subprocess.run(
                f'python3 scripts/analyze_commits_enhanced.py {repo}',
                shell=True, capture_output=True, text=True, check=True
            )
            analysis = json.loads(result.stdout)
            
            for alert in analysis.get('alerts', []):
                if alert['type'] == 'critical':
                    # Send macOS notification
                    send_macos_notification(
                        f"Product Owner AI - {alert['title']}", 
                        alert['message']
                    )
                    
                    # Send real email
                    email_body = f"""🚨 CRITICAL ALERT: {alert['title']}

Repository: {repo}
Issue: {alert['message']}
Suggestion: {alert['suggestion']}

ANALYSIS SUMMARY:
- Decisions Deferred: {analysis.get('summary', {}).get('decisions_deferred', 0)}
- Decisions Made: {analysis.get('summary', {}).get('decisions_made', 0)}
- Decision Areas: {', '.join(analysis.get('summary', {}).get('decision_areas', {}).keys())}

Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---
Product Owner AI - Autonomous Strategic Guidance
Monitoring your repositories 24/7 to prevent decision paralysis.
"""
                    send_real_email("Critical Alert Detected", email_body)
                    
        except Exception as e:
            print(f"❌ Error analyzing {repo}: {e}")
    
    print("✅ Monitoring complete - notification + email sent")

if __name__ == "__main__":
    main()
