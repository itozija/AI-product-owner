#!/usr/bin/env python3
"""
Analyze GitHub commits for product decision patterns across multiple repos.
Outputs JSON with decision metrics, patterns, and actionable insights.
"""
import json
import sys
import subprocess
from datetime import datetime, timedelta
from collections import defaultdict

def run_gh_command(cmd):
    """Execute gh CLI command and return output."""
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
        print(f"Error running command: {e}", file=sys.stderr)
        return None

def analyze_commit_message(message):
    """Extract decision indicators from commit message."""
    message_lower = message.lower()
    
    # Decision keywords
    decided_keywords = ['decided', 'choosing', 'selected', 'going with', 'picked']
    deferred_keywords = ['postponing', 'deferring', 'later', 'todo', 'tbd', 'fix later', 'technical debt']
    question_keywords = ['should we', 'considering', 'evaluating', 'maybe']
    
    decision_type = 'unknown'
    if any(k in message_lower for k in decided_keywords):
        decision_type = 'decided'
    elif any(k in message_lower for k in deferred_keywords):
        decision_type = 'deferred'
    elif any(k in message_lower for k in question_keywords):
        decision_type = 'questioning'
    
    # Extract decision areas (basic heuristic)
    areas = []
    area_keywords = {
        'database': ['database', 'db', 'postgres', 'mongo', 'sql'],
        'frontend': ['frontend', 'react', 'vue', 'ui', 'interface', 'component'],
        'backend': ['backend', 'api', 'server', 'node', 'endpoint'],
        'auth': ['auth', 'authentication', 'login', 'user', 'session'],
        'deployment': ['deploy', 'hosting', 'cloud', 'aws', 'gcp', 'docker'],
        'architecture': ['architecture', 'design', 'structure', 'pattern'],
        'testing': ['test', 'testing', 'spec', 'coverage'],
        'feature': ['feature', 'functionality', 'capability'],
        'bugfix': ['fix', 'bug', 'issue', 'error', 'crash'],
        'refactor': ['refactor', 'cleanup', 'reorganize']
    }
    
    for area, keywords in area_keywords.items():
        if any(k in message_lower for k in keywords):
            areas.append(area)
    
    # Detect technical debt markers
    tech_debt_markers = ['fix later', 'hack', 'workaround', 'temporary', 'todo', 'fixme']
    has_tech_debt = any(marker in message_lower for marker in tech_debt_markers)
    
    return {
        'type': decision_type,
        'areas': areas,
        'has_temporal_hedge': any(w in message_lower for w in ['for now', 'currently', 'temporary']),
        'has_tech_debt': has_tech_debt
    }

def analyze_repo(repo, limit=50, since_date=None):
    """Analyze recent commits in a repository."""
    # Build API query
    api_query = f'repos/{repo}/commits'
    if since_date:
        api_query += f'?since={since_date}'
    
    # Get recent commits
    commits_json = run_gh_command(
        f'gh api {api_query} --jq \'.[] | '
        f'{{sha: .sha, message: .commit.message, '
        f'date: .commit.author.date, author: .commit.author.name}}\' | '
        f'jq -s \'.[:{limit}]\''
    )
    
    if not commits_json:
        return None
    
    commits = json.loads(commits_json)
    
    # Analysis metrics
    metrics = {
        'repo': repo,
        'total_commits': len(commits),
        'decision_commits': 0,
        'deferred_commits': 0,
        'tech_debt_commits': 0,
        'decision_areas': defaultdict(int),
        'patterns': [],
        'commits_by_area': defaultdict(list),
        'deferred_items': []
    }
    
    # Analyze each commit
    for i, commit in enumerate(commits):
        analysis = analyze_commit_message(commit['message'])
        
        if analysis['type'] in ['decided', 'deferred', 'questioning']:
            metrics['decision_commits'] += 1
        
        if analysis['type'] == 'deferred':
            metrics['deferred_commits'] += 1
            metrics['deferred_items'].append({
                'sha': commit['sha'][:7],
                'date': commit['date'],
                'message': commit['message'],
                'age_days': (datetime.now(datetime.fromisoformat(commit['date'].replace('Z', '+00:00')).tzinfo) - 
                           datetime.fromisoformat(commit['date'].replace('Z', '+00:00'))).days
            })
        
        if analysis['has_tech_debt']:
            metrics['tech_debt_commits'] += 1
        
        for area in analysis['areas']:
            metrics['decision_areas'][area] += 1
            metrics['commits_by_area'][area].append(commit['sha'][:7])
        
        # Detect rapid changes (commits within 5 minutes)
        if i < len(commits) - 1:
            current_time = datetime.fromisoformat(commit['date'].replace('Z', '+00:00'))
            next_time = datetime.fromisoformat(commits[i+1]['date'].replace('Z', '+00:00'))
            time_diff = abs((current_time - next_time).total_seconds())
            
            if time_diff < 300:  # 5 minutes
                metrics['patterns'].append({
                    'type': 'rapid_commits',
                    'commits': [commit['sha'][:7], commits[i+1]['sha'][:7]],
                    'time_diff_seconds': time_diff
                })
    
    # Detect focus spread (working on >3 areas)
    active_areas = [area for area, count in metrics['decision_areas'].items() if count >= 2]
    if len(active_areas) > 3:
        metrics['patterns'].append({
            'type': 'focus_spread',
            'areas': active_areas,
            'count': len(active_areas)
        })
    
    # Convert defaultdict to regular dict for JSON serialization
    metrics['decision_areas'] = dict(metrics['decision_areas'])
    metrics['commits_by_area'] = dict(metrics['commits_by_area'])
    
    return metrics

def analyze_multi_repo(repos, limit=50, since_date=None):
    """Analyze multiple repositories and aggregate insights."""
    all_metrics = []
    
    for repo in repos:
        print(f"Analyzing {repo}...", file=sys.stderr)
        metrics = analyze_repo(repo, limit, since_date)
        if metrics:
            all_metrics.append(metrics)
    
    # Aggregate insights
    aggregate = {
        'repos_analyzed': len(all_metrics),
        'total_commits': sum(m['total_commits'] for m in all_metrics),
        'total_deferred': sum(m['deferred_commits'] for m in all_metrics),
        'total_tech_debt': sum(m['tech_debt_commits'] for m in all_metrics),
        'repos': all_metrics,
        'insights': []
    }
    
    # Generate actionable insights
    
    # Procrastination alerts (deferred items aging > 3 days)
    aged_deferrals = []
    for m in all_metrics:
        for item in m['deferred_items']:
            if item['age_days'] > 3:
                aged_deferrals.append({
                    'repo': m['repo'],
                    'item': item
                })
    
    if aged_deferrals:
        aggregate['insights'].append({
            'type': 'procrastination_alert',
            'severity': 'medium',
            'count': len(aged_deferrals),
            'message': f"{len(aged_deferrals)} deferred decision(s) aging beyond 3 days",
            'items': aged_deferrals[:5]  # Top 5
        })
    
    # Focus spread detection
    for m in all_metrics:
        focus_patterns = [p for p in m['patterns'] if p['type'] == 'focus_spread']
        if focus_patterns:
            aggregate['insights'].append({
                'type': 'focus_spread',
                'severity': 'medium',
                'repo': m['repo'],
                'areas': focus_patterns[0]['areas'],
                'message': f"Working on {focus_patterns[0]['count']} different areas in {m['repo']}"
            })
    
    # High churn detection
    rapid_patterns = []
    for m in all_metrics:
        rapid = [p for p in m['patterns'] if p['type'] == 'rapid_commits']
        if len(rapid) >= 3:
            rapid_patterns.append({'repo': m['repo'], 'count': len(rapid)})
    
    if rapid_patterns:
        aggregate['insights'].append({
            'type': 'high_churn',
            'severity': 'high',
            'repos': rapid_patterns,
            'message': f"High commit churn detected in {len(rapid_patterns)} repo(s)"
        })
    
    # Technical debt accumulation
    if aggregate['total_tech_debt'] > 5:
        aggregate['insights'].append({
            'type': 'tech_debt_warning',
            'severity': 'medium',
            'count': aggregate['total_tech_debt'],
            'message': f"{aggregate['total_tech_debt']} 'fix later' decisions this period"
        })
    
    return aggregate

def main():
    if len(sys.argv) < 2:
        print("Usage: analyze_commits.py <owner/repo1,owner/repo2,...> [limit] [since_date]", file=sys.stderr)
        print("Example: analyze_commits.py username/repo1,username/repo2 50 2026-02-10T00:00:00Z", file=sys.stderr)
        sys.exit(1)
    
    repos = sys.argv[1].split(',')
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 50
    since_date = sys.argv[3] if len(sys.argv) > 3 else None
    
    if len(repos) == 1:
        metrics = analyze_repo(repos[0], limit, since_date)
    else:
        metrics = analyze_multi_repo(repos, limit, since_date)
    
    if metrics:
        print(json.dumps(metrics, indent=2))
    else:
        sys.exit(1)

if __name__ == '__main__':
    main()
