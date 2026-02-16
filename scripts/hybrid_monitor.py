#!/usr/bin/env python3
"""
Hybrid Product Owner Monitor - Runs 24/7 in OpenClaw
- Local analysis every 2 hours (0 API calls)
- AI summary when patterns detected (minimal API)
- Sends alerts via OpenClaw messaging
"""
import json
import subprocess
import sys
from datetime import datetime
import requests

def run_local_analysis(repos):
    """Run local analysis (0 API calls)"""
    results = []
    for repo in repos.split(','):
        try:
            result = subprocess.run(
                f'python3 scripts/analyze_commits_enhanced.py {repo}',
                shell=True, capture_output=True, text=True, check=True
            )
            analysis = json.loads(result.stdout)
            results.append(analysis)
        except:
            continue
    return results

def needs_ai_summary(analyses):
    """Check if AI summary needed (smart triggering)"""
    for analysis in analyses:
        if analysis['alerts']:  # Any alerts detected
            return True
        if analysis['summary']['decisions_deferred'] >= 3:  # High decision debt
            return True
    return False

def send_alert_via_openclaw(message):
    """Send alert through OpenClaw messaging system"""
    try:
        # This would integrate with OpenClaw's messaging
        subprocess.run(f"echo \"{message}\" | openclaw message send --target whatsapp", shell=True)
        # In real setup: openclaw message send --message "{message}"
    except:
        pass

def main():
    repos = sys.argv[1] if len(sys.argv) > 1 else "username/repo1,username/repo2"
    
    # 1. Run local analysis (always free)
    analyses = run_local_analysis(repos)
    
    # 2. Check for immediate alerts
    for analysis in analyses:
        for alert in analysis.get('alerts', []):
            if alert['type'] == 'critical':
                send_alert_via_openclaw(f"🚨 {alert['title']}: {alert['message']}")
    
    # 3. Only use AI if patterns detected (smart API usage)
    if needs_ai_summary(analyses):
        print("Patterns detected - would trigger AI summary here")
        # This is where we'd make 1 API call for strategic guidance
    
    print(f"✅ Monitoring complete - {len(analyses)} repos analyzed")

if __name__ == "__main__":
    main()
