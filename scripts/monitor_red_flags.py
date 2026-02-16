#!/usr/bin/env python3
"""
Red flag monitoring system for solo founders.
Detects critical patterns and generates alerts.
"""
import json
import sys
import subprocess
from datetime import datetime, timedelta
from collections import defaultdict

def run_command(cmd):
    """Execute shell command and return output."""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"Error: {e}", file=sys.stderr)
        return None

def load_state(state_file):
    """Load previous monitoring state."""
    try:
        with open(state_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            'last_check': None,
            'tracked_deferrals': {},
            'tracked_features': {},
            'alert_history': []
        }

def save_state(state_file, state):
    """Save monitoring state."""
    with open(state_file, 'w') as f:
        json.dump(state, indent=2, fp=f)

def detect_red_flags(analysis, state):
    """Detect red flags from analysis data."""
    critical_flags = []
    warning_flags = []
    
    # For single repo
    if 'repos' not in analysis:
        repos = [analysis]
    else:
        repos = analysis['repos']
    
    for repo_data in repos:
        repo = repo_data['repo']
        
        # 🚨 CRITICAL: Decision Paralysis
        # Same decision appears 3+ times without resolution
        decision_messages = defaultdict(int)
        for item in repo_data.get('deferred_items', []):
            # Extract key decision topic (simplified heuristic)
            msg_lower = item['message'].lower()
            for keyword in ['database', 'auth', 'frontend', 'backend', 'deployment']:
                if keyword in msg_lower:
                    decision_messages[keyword] += 1
        
        for topic, count in decision_messages.items():
            if count >= 3:
                critical_flags.append({
                    'type': 'decision_paralysis',
                    'severity': 'critical',
                    'repo': repo,
                    'topic': topic,
                    'count': count,
                    'message': f"Decision paralysis: '{topic}' decision appears {count} times without resolution",
                    'suggestion': f"Time to decide on {topic}. Pick one option and commit, even if imperfect. You can always iterate."
                })
        
        # 🚨 CRITICAL: Scope Creep
        # Working on 5+ different areas in recent commits
        areas = repo_data.get('decision_areas', {})
        if len(areas) >= 5:
            critical_flags.append({
                'type': 'scope_creep',
                'severity': 'critical',
                'repo': repo,
                'areas': list(areas.keys()),
                'count': len(areas),
                'message': f"Scope creep: Working on {len(areas)} different areas simultaneously",
                'suggestion': f"Pick your top priority from: {', '.join(list(areas.keys())[:3])}. Ship one thing fully before jumping."
            })
        
        # 🚨 CRITICAL: Backtracking
        # Rapid commits (< 5 min apart) suggest reversals
        rapid_patterns = [p for p in repo_data.get('patterns', []) if p['type'] == 'rapid_commits']
        if len(rapid_patterns) >= 3:
            critical_flags.append({
                'type': 'backtracking',
                'severity': 'critical',
                'repo': repo,
                'count': len(rapid_patterns),
                'message': f"Backtracking: {len(rapid_patterns)} rapid commit reversals detected",
                'suggestion': "Take a breath. Use the 24-hour rule for architectural decisions. Sleep on it."
            })
        
        # 🚨 CRITICAL: Procrastination Spiral
        # Deferred items aging > 7 days
        old_deferrals = [item for item in repo_data.get('deferred_items', []) if item['age_days'] > 7]
        if old_deferrals:
            for item in old_deferrals:
                critical_flags.append({
                    'type': 'procrastination_spiral',
                    'severity': 'critical',
                    'repo': repo,
                    'item': item,
                    'age_days': item['age_days'],
                    'message': f"Procrastination spiral: Decision deferred {item['age_days']} days",
                    'suggestion': f"'{item['message'][:50]}...' has been pending {item['age_days']} days. Ready to make the call?"
                })
        
        # ⚠️ WARNING: Focus Drift
        # Working on 3+ different areas
        if 3 <= len(areas) < 5:
            warning_flags.append({
                'type': 'focus_drift',
                'severity': 'warning',
                'repo': repo,
                'areas': list(areas.keys()),
                'message': f"Focus drift: Splitting time across {len(areas)} areas",
                'suggestion': f"You're working on: {', '.join(areas.keys())}. Which one creates the most user value?"
            })
        
        # ⚠️ WARNING: Tech Debt Accumulation
        # 3+ "fix later" commits
        tech_debt_count = repo_data.get('tech_debt_commits', 0)
        if tech_debt_count >= 3:
            warning_flags.append({
                'type': 'tech_debt_accumulation',
                'severity': 'warning',
                'repo': repo,
                'count': tech_debt_count,
                'message': f"Tech debt accumulation: {tech_debt_count} 'fix later' commits this week",
                'suggestion': f"You have {tech_debt_count} deferred fixes. Schedule 2 hours this week to clear the backlog."
            })
    
    # Aggregate insights if multi-repo
    if 'insights' in analysis:
        for insight in analysis['insights']:
            if insight['type'] == 'high_churn' and insight['severity'] == 'high':
                critical_flags.append({
                    'type': 'high_churn',
                    'severity': 'critical',
                    'message': insight['message'],
                    'suggestion': "High churn detected. Are you making decisions too quickly? Try the 10-10-10 rule."
                })
    
    return {
        'critical': critical_flags,
        'warnings': warning_flags,
        'timestamp': datetime.now().isoformat()
    }

def format_alert(flag, alert_type='critical'):
    """Format a red flag as a brief, actionable alert."""
    emoji = '🚨' if alert_type == 'critical' else '⚠️'
    
    # Brief, non-judgmental message
    alert = f"{emoji} **{flag['type'].replace('_', ' ').title()}**\n"
    alert += f"{flag['suggestion']}\n"
    
    return alert

def should_send_alert(flag, state):
    """Check if we should send this alert (avoid spam)."""
    # Don't repeat the same alert within 24 hours
    alert_key = f"{flag['type']}:{flag.get('repo', 'all')}:{flag.get('topic', '')}"
    
    for past_alert in state.get('alert_history', []):
        if past_alert['key'] == alert_key:
            # Check if it was sent within 24 hours
            past_time = datetime.fromisoformat(past_alert['timestamp'])
            if datetime.now() - past_time < timedelta(hours=24):
                return False
    
    return True

def main():
    if len(sys.argv) < 3:
        print("Usage: monitor_red_flags.py <state_file> <repos_csv>", file=sys.stderr)
        print("Example: monitor_red_flags.py state.json username/repo1,username/repo2", file=sys.stderr)
        sys.exit(1)
    
    state_file = sys.argv[1]
    repos = sys.argv[2]
    
    # Load previous state
    state = load_state(state_file)
    
    # Run analysis
    print(f"Analyzing repos: {repos}", file=sys.stderr)
    analysis_json = run_command(
        f"python3 {sys.path[0]}/analyze_commits.py {repos} 50"
    )
    
    if not analysis_json:
        print("Analysis failed", file=sys.stderr)
        sys.exit(1)
    
    analysis = json.loads(analysis_json)
    
    # Detect red flags
    flags = detect_red_flags(analysis, state)
    
    # Prepare output
    output = {
        'timestamp': flags['timestamp'],
        'critical_alerts': [],
        'warning_digest': [],
        'state_updated': False
    }
    
    # Process critical flags (immediate alerts)
    for flag in flags['critical']:
        if should_send_alert(flag, state):
            alert = format_alert(flag, 'critical')
            output['critical_alerts'].append(alert)
            
            # Record in alert history
            state['alert_history'].append({
                'key': f"{flag['type']}:{flag.get('repo', 'all')}:{flag.get('topic', '')}",
                'timestamp': datetime.now().isoformat(),
                'flag': flag
            })
            output['state_updated'] = True
    
    # Process warnings (queue for daily digest)
    for flag in flags['warnings']:
        alert = format_alert(flag, 'warning')
        output['warning_digest'].append(alert)
    
    # Update state
    state['last_check'] = datetime.now().isoformat()
    
    # Clean old alerts (>7 days)
    cutoff = datetime.now() - timedelta(days=7)
    state['alert_history'] = [
        a for a in state['alert_history']
        if datetime.fromisoformat(a['timestamp']) > cutoff
    ]
    
    save_state(state_file, state)
    
    # Output results
    print(json.dumps(output, indent=2))

if __name__ == '__main__':
    main()
