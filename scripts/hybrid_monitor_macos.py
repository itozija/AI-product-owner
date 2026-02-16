#!/usr/bin/env python3
"""
Product Owner Monitor with macOS Notifications
"""
import json
import subprocess
import sys
from datetime import datetime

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
            
            # Send notifications for critical issues
            for alert in analysis.get('alerts', []):
                if alert['type'] == 'critical':
                    send_macos_notification(
                        f"Product Owner AI - {alert['title']}", 
                        alert['message']
                    )
                    
        except Exception as e:
            print(f"❌ Error analyzing {repo}: {e}")
    
    print("✅ Monitoring complete")

if __name__ == "__main__":
    main()
