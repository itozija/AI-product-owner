#!/usr/bin/env python3
"""
Enhanced commit analyzer - catches realistic developer language
"""
import json
import re
from collections import defaultdict
from datetime import datetime
import subprocess
import sys

# Realistic developer decision patterns
DECISION_PATTERNS = {
    'decisions_made': [r'decided on', r'going with', r'chose', r'picked'],
    'decisions_deferred': [r'deferred', r'postpone', r'later', r'TODO', r'FIXME', r'need to choose', r'need to decide'],
    'decision_uncertainty': [r'not sure', r'maybe', r'might', r'probably', r'thinking about'],
    'tech_debt': [r'hack', r'quick fix', r'temporary', r'workaround', r'for now'],
    'backtracking': [r'revert', r'undo', r'back out', r'rollback', r'remove'],
}

def analyze_commit_patterns(commits_data):
    """Analyze decision patterns in commits"""
    results = {
        'total_commits': len(commits_data),
        'decisions_made': 0,
        'decisions_deferred': 0,
        'decision_uncertainty': 0,
        'tech_debt_signals': 0,
        'backtracking': 0,
        'decision_areas': defaultdict(int),
        'commit_details': []
    }
    
    for commit_obj in commits_data:
        message = commit_obj['commit']['message']
        commit_analysis = {'message': message, 'patterns': []}
        
        # Check each pattern type
        for pattern_type, patterns in DECISION_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, message, re.IGNORECASE):
                    results[pattern_type] += 1
                    commit_analysis['patterns'].append(pattern_type)
                    
                    # Extract decision areas
                    if 'database' in message.lower():
                        results['decision_areas']['database'] += 1
                    elif 'frontend' in message.lower() or 'react' in message.lower():
                        results['decision_areas']['frontend'] += 1
                    elif 'auth' in message.lower():
                        results['decision_areas']['authentication'] += 1
        
        if commit_analysis['patterns']:
            results['commit_details'].append(commit_analysis)
    
    return results

def generate_smart_alerts(analysis):
    """Generate intelligent alerts based on patterns"""
    alerts = []
    
    # Decision paralysis detection
    if analysis['decisions_deferred'] >= 2:
        alerts.append({
            'type': 'critical',
            'title': 'Decision Paralysis Detected',
            'message': f'🚨 Found {analysis["decisions_deferred"]} deferred decisions. Time to make some calls!',
            'suggestion': 'Pick the most impactful decision and commit to it today.'
        })
    
    # Good decision making
    if analysis['decisions_made'] >= 2:
        alerts.append({
            'type': 'positive',
            'title': 'Good Decision Velocity',
            'message': f'✅ {analysis["decisions_made"]} decisions made recently. Good progress!',
            'suggestion': 'Keep this momentum going.'
        })
    
    # Focus spread
    decision_areas = len(analysis['decision_areas'])
    if decision_areas >= 3:
        areas = list(analysis['decision_areas'].keys())
        alerts.append({
            'type': 'warning',
            'title': 'Focus Spread',
            'message': f'⚠️ Working on {decision_areas} different areas: {", ".join(areas)}',
            'suggestion': 'Consider focusing on one area to ship faster.'
        })
    
    return alerts

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 analyze_commits_enhanced.py repo_name")
        sys.exit(1)
    
    repo = sys.argv[1]
    
    try:
        result = subprocess.run(
            f'gh api "repos/{repo}/commits?per_page=20"',
            shell=True, capture_output=True, text=True, check=True
        )
        commits_data = json.loads(result.stdout)
        
        analysis = analyze_commit_patterns(commits_data)
        alerts = generate_smart_alerts(analysis)
        
        output = {
            'timestamp': datetime.now().isoformat(),
            'repo': repo,
            'summary': {
                'commits_analyzed': analysis['total_commits'],
                'decisions_made': analysis['decisions_made'],
                'decisions_deferred': analysis['decisions_deferred'],
                'decision_areas': dict(analysis['decision_areas'])
            },
            'alerts': alerts,
            'api_calls_used': 0,
            'performance': 'ENHANCED_LOCAL_PROCESSING'
        }
        
        print(json.dumps(output, indent=2))
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
