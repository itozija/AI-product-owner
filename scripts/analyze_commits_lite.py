#!/usr/bin/env python3
"""
Lightweight commit analyzer - minimal API usage
"""
import json
import re
from collections import defaultdict
from datetime import datetime, timezone
import subprocess
import sys

# Local pattern matching (NO API calls)
DECISION_PATTERNS = {
    'deferred': [r'TODO', r'FIXME', r'decide later', r'postpone', r'for now'],
    'tech_debt': [r'hack', r'quick fix', r'temporary', r'workaround'],
    'backtrack': [r'revert', r'undo', r'back out', r'rollback'],
    'uncertainty': [r'\?', r'not sure', r'maybe', r'might', r'probably']
}

def analyze_local_patterns(commits_data):
    """Analyze patterns without API calls"""
    results = {
        'decisions_deferred': 0,
        'tech_debt_commits': 0,
        'backtrack_count': 0,
        'uncertainty_signals': 0,
        'rapid_commits': [],
        'focus_areas': defaultdict(int),
        'total_commits': len(commits_data)
    }
    
    prev_date = None
    
    for i, commit_obj in enumerate(commits_data):
        # GitHub API structure: commit_obj.commit.message
        message = commit_obj['commit']['message'].lower()
        commit_date = commit_obj['commit']['author']['date']
        
        # Count pattern matches
        for pattern_type, patterns in DECISION_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, message, re.IGNORECASE):
                    if pattern_type == 'deferred':
                        results['decisions_deferred'] += 1
                    elif pattern_type == 'tech_debt':
                        results['tech_debt_commits'] += 1
                    elif pattern_type == 'backtrack':
                        results['backtrack_count'] += 1
                    elif pattern_type == 'uncertainty':
                        results['uncertainty_signals'] += 1
        
        # Check for rapid commits (same day, multiple commits)
        if prev_date and commit_date == prev_date:
            results['rapid_commits'].append(commit_obj['sha'][:7])
        prev_date = commit_date
    
    return results

def generate_alerts_local(analysis):
    """Generate alerts using local logic (NO API calls)"""
    alerts = []
    
    # Critical thresholds
    if len(analysis['rapid_commits']) >= 2:
        alerts.append({
            'type': 'critical',
            'message': f'🚨 **Decision Churn**: {len(analysis["rapid_commits"])} rapid commits detected. Take a breath before committing.'
        })
    
    if analysis['decisions_deferred'] >= 2:
        alerts.append({
            'type': 'critical', 
            'message': f'🚨 **Decision Debt**: {analysis["decisions_deferred"]} deferred decisions. Time to decide.'
        })
    
    if analysis['backtrack_count'] >= 1:
        alerts.append({
            'type': 'warning',
            'message': '⚠️ **Backtracking**: Reversals detected. Use 24-hour rule for big decisions.'
        })
        
    if analysis['uncertainty_signals'] >= 2:
        alerts.append({
            'type': 'warning',
            'message': '⚠️ **Decision Uncertainty**: Multiple uncertainty signals. Commit to a direction.'
        })
    
    return alerts

# Main execution
if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 analyze_commits_lite.py repo_name")
        sys.exit(1)
    
    repo = sys.argv[1]
    
    try:
        # Get commits using GitHub CLI
        result = subprocess.run(
            f'gh api repos/{repo}/commits?per_page=20',
            shell=True, capture_output=True, text=True, check=True
        )
        commits_data = json.loads(result.stdout)
        
        # Process locally (ZERO API calls)
        analysis = analyze_local_patterns(commits_data)
        alerts = generate_alerts_local(analysis)
        
        # Output results
        output = {
            'timestamp': datetime.now().isoformat(),
            'repo': repo,
            'commits_analyzed': analysis['total_commits'],
            'patterns_detected': {
                'deferred_decisions': analysis['decisions_deferred'],
                'tech_debt': analysis['tech_debt_commits'], 
                'backtracking': analysis['backtrack_count'],
                'uncertainty': analysis['uncertainty_signals']
            },
            'alerts': alerts,
            'api_calls_used': 0,
            'performance': 'LOCAL_PROCESSING_ONLY'
        }
        
        print(json.dumps(output, indent=2))
        
    except subprocess.CalledProcessError as e:
        print(f"Error fetching commits: {e}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error parsing GitHub response: {e}")
        sys.exit(1)
