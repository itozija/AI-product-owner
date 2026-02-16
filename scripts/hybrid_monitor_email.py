#!/usr/bin/env python3
"""
Product Owner Monitor with macOS Notifications + Email Alerts
"""
import json
import subprocess
import sys
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Email configuration - update these
YOUR_EMAIL = "YOUR_EMAIL@gmail.com"  # Update this
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

def send_email_alert(subject, message):
    """Send email alert using macOS mail command"""
    try:
        # Use macOS built-in mail command (simpler than SMTP)
        subprocess.run([
            'mail', '-s', f'Product Owner AI: {subject}', YOUR_EMAIL
        ], input=message, text=True, check=True)
        print(f"📧 Email sent: {subject}")
        return True
    except Exception as e:
        print(f"❌ Email failed: {e}")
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
    alerts_sent = 0
    email_summary = []
    
    for repo in repos.split(','):
        try:
            result = subprocess.run(
                f'python3 scripts/analyze_commits_enhanced.py {repo}',
                shell=True, capture_output=True, text=True, check=True
            )
            analysis = json.loads(result.stdout)
            
            # Process alerts
            for alert in analysis.get('alerts', []):
                if alert['type'] == 'critical':
                    # Send immediate macOS notification
                    send_macos_notification(
                        f"Product Owner AI - {alert['title']}", 
                        alert['message']
                    )
                    
                    # Add to email summary
                    email_summary.append(f"""
🚨 CRITICAL: {alert['title']}
Repository: {repo}
Issue: {alert['message']}
Suggestion: {alert['suggestion']}
Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
""")
                    alerts_sent += 1
                    
        except Exception as e:
            print(f"❌ Error analyzing {repo}: {e}")
    
    # Send email summary if there were alerts
    if email_summary:
        email_body = f"""
Product Owner AI - Alert Summary

Total Critical Alerts: {alerts_sent}
Repositories Monitored: {repos}

ALERTS:
{''.join(email_summary)}

---
Product Owner AI - Automated Strategic Guidance
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        send_email_alert("Critical Alerts Detected", email_body)
    
    print(f"✅ Monitoring complete - {alerts_sent} alerts sent (notification + email)")

if __name__ == "__main__":
    main()
