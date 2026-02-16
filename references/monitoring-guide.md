# Red Flag Monitoring Guide

## Automatic Red Flag Detection System

This system monitors your GitHub activity and sends proactive alerts when problematic patterns emerge.

## Red Flag Categories

### 🚨 Critical Red Flags (Immediate WhatsApp Alerts)

**Decision Paralysis**
- **Pattern**: Same decision appears 3+ times without resolution
- **Example**: "database" mentioned in 3 different TODO commits
- **Alert**: "Decision paralysis: 'database' decision appears 3 times without resolution. Time to decide. Pick one option and commit, even if imperfect."
- **Why it matters**: Indicates analysis paralysis blocking progress

**Scope Creep**
- **Pattern**: Working on 5+ different areas simultaneously
- **Example**: Commits touching database, frontend, backend, auth, deployment in same day
- **Alert**: "Scope creep: Working on 5 different areas simultaneously. Pick your top priority from: database, frontend, backend. Ship one thing fully before jumping."
- **Why it matters**: Diluted focus prevents shipping anything

**Backtracking**
- **Pattern**: 3+ rapid commit reversals (< 5 min apart)
- **Example**: Commit → revert → commit → revert pattern
- **Alert**: "Backtracking: 3 rapid commit reversals detected. Take a breath. Use the 24-hour rule for architectural decisions."
- **Why it matters**: Reactive decision-making, decision instability

**Procrastination Spiral**
- **Pattern**: "TODO later" items aging > 7 days
- **Example**: Database decision deferred 10 days ago, still unresolved
- **Alert**: "Procrastination spiral: Decision deferred 10 days. 'TODO: decide on database...' has been pending 10 days. Ready to make the call?"
- **Why it matters**: Accumulating decision debt blocks progress

**Feature Jumping**
- **Pattern**: Starting new features before finishing current ones
- **Detection**: Multiple "started X feature" commits with no "shipped X" or completion markers
- **Alert**: "Feature jumping: 3 features started this week, 0 finished. Suggest focusing on [feature X] first?"
- **Why it matters**: Incomplete work = no user value delivered

### ⚠️ Warning Flags (Daily 9am Digest)

**Focus Drift**
- **Pattern**: Splitting time across 3-4 unrelated areas
- **Alert**: "Focus drift: You're working on database, frontend, deployment. Which one creates the most user value?"

**Tech Debt Accumulation**
- **Pattern**: 3+ "fix later" commits in a week
- **Alert**: "Tech debt accumulation: 5 'fix later' commits this week. Schedule 2 hours this week to clear the backlog."

**User Avoidance**
- **Pattern**: 20+ commits with 0 user research mentions
- **Alert**: "User avoidance: 25 commits this week, but no user conversations logged. Try talking to 3 users about [feature] today."

**Over-Engineering**
- **Pattern**: 80%+ time on non-core features
- **Alert**: "Over-engineering: 15 of 18 commits on tooling/infrastructure. When's the last time you shipped user-facing value?"

## Alert Behavior

### De-duplication
- Same alert won't repeat within 24 hours
- Prevents alert fatigue
- State tracked in `memory/product-owner-state.json`

### Alert Format
All alerts follow this pattern:
1. **Brief headline** (1 line, describes the pattern)
2. **Actionable suggestion** (specific next step)
3. **Non-judgmental tone** (coaching, not criticism)

**Good example:**
> 🚨 **Decision Paralysis**
> Database decision has been deferred 8 days. Ready to make the call? Pick PostgreSQL or MongoDB and commit — you can always migrate later.

**Bad example:**
> ⚠️ You're being indecisive again. You need to stop procrastinating and make a decision about the database already.

### Delivery Channels

**Critical Alerts** → Immediate WhatsApp message
**Warnings** → Batched into daily 9am summary

## Monitoring Schedule

### Work Hours (9am - 7pm)
- Check every **2 hours**: 9am, 11am, 1pm, 3pm, 5pm, 7pm
- Run analysis on all configured repos
- Send immediate alerts for critical flags
- Queue warnings for next morning

### Daily Summary (9am)
- Aggregate warnings from previous day
- Include question: "What's your main priority today?"
- Brief, actionable format

### Weekly Summary (Friday 9am)
- Decision velocity (decisions made vs deferred)
- Focus areas breakdown
- Wins (things shipped)
- Strategic recommendations for next week

## Setup Instructions

### 1. Configure Repos to Monitor

Edit `memory/product-owner-config.json`:
```json
{
  "repos": [
    "itozija/product-owner-test",
    "itozija/app1",
    "itozija/app2"
  ],
  "work_hours": {
    "start": 9,
    "end": 19,
    "timezone": "America/New_York"
  },
  "alert_channel": "whatsapp"
}
```

### 2. Create Monitoring Cron Job

The skill will create this cron job automatically:

**Every 2 hours during work hours:**
```json
{
  "name": "Product Owner - Red Flag Monitoring",
  "schedule": {
    "kind": "cron",
    "expr": "0 9,11,13,15,17,19 * * *",
    "tz": "America/New_York"
  },
  "payload": {
    "kind": "systemEvent",
    "text": "Run product-owner red flag monitoring check"
  },
  "sessionTarget": "main",
  "enabled": true
}
```

**Daily summary (9am):**
```json
{
  "name": "Product Owner - Daily Check-in",
  "schedule": {
    "kind": "cron",
    "expr": "0 9 * * *",
    "tz": "America/New_York"
  },
  "payload": {
    "kind": "systemEvent",
    "text": "Send product-owner daily summary and ask: What's your main priority today?"
  },
  "sessionTarget": "main",
  "enabled": true
}
```

**Weekly summary (Friday 9am):**
```json
{
  "name": "Product Owner - Weekly Summary",
  "schedule": {
    "kind": "cron",
    "expr": "0 9 * * 5",
    "tz": "America/New_York"
  },
  "payload": {
    "kind": "systemEvent",
    "text": "Send product-owner weekly summary"
  },
  "sessionTarget": "main",
  "enabled": true
}
```

### 3. Initialize State File

Create `memory/product-owner-state.json`:
```json
{
  "last_check": null,
  "tracked_deferrals": {},
  "tracked_features": {},
  "alert_history": []
}
```

## Manual Testing

### Test Red Flag Detection
```bash
python3 product-owner/scripts/monitor_red_flags.py \
  memory/product-owner-state.json \
  itozija/product-owner-test
```

### Test Multi-Repo
```bash
python3 product-owner/scripts/monitor_red_flags.py \
  memory/product-owner-state.json \
  itozija/repo1,itozija/repo2,itozija/repo3
```

## Workflow Integration

When a red flag alert fires:

1. **Script detects pattern** → `monitor_red_flags.py` outputs JSON
2. **Agent reads output** → Parses critical alerts
3. **Agent sends alert** → Uses `message` tool to send to WhatsApp
4. **State updated** → Prevents duplicate alerts
5. **User receives** → Brief, actionable message on phone

Example agent workflow:
```
[System Event: Run product-owner red flag monitoring check]

Agent executes:
1. python3 product-owner/scripts/monitor_red_flags.py memory/product-owner-state.json itozija/repo1,itozija/repo2
2. Parse JSON output
3. For each critical alert:
   - message(action=send, channel=whatsapp, message=<alert_text>)
4. Store warnings for morning digest
```

## Customization

### Adjust Thresholds

Edit `monitor_red_flags.py` to tune sensitivity:

```python
# Decision paralysis: 3+ → 5+
if count >= 5:  # Less sensitive

# Scope creep: 5+ → 4+
if len(areas) >= 4:  # More sensitive

# Procrastination: 7 days → 5 days
if item['age_days'] > 5:  # More aggressive
```

### Add Custom Red Flags

Add new detection logic in `detect_red_flags()`:

```python
# Example: User Research Avoidance
user_mentions = sum(1 for c in commits if 'user' in c['message'].lower())
if repo_data['total_commits'] > 20 and user_mentions == 0:
    critical_flags.append({
        'type': 'user_avoidance',
        'message': 'No user research mentions in 20+ commits',
        'suggestion': 'Try talking to 3 users today about your latest feature'
    })
```

## Troubleshooting

**Alerts not sending?**
- Check `memory/product-owner-state.json` for alert history
- Verify WhatsApp is connected: `openclaw channels status`
- Check cron status: `openclaw cron list`

**Too many alerts?**
- Increase threshold values in `monitor_red_flags.py`
- Adjust de-duplication window (default 24h)

**Missing patterns?**
- Review `analyze_commits.py` keyword lists
- Add domain-specific keywords for your project

## Best Practices

1. **Start conservative** - Use default thresholds, tune over time
2. **Review weekly** - Are alerts actionable? Adjust if too noisy
3. **Act on critical alerts** - If you ignore them, they lose value
4. **Batch warnings** - Don't let warnings interrupt flow, review at set times
5. **Track patterns** - Are the same red flags recurring? Address root causes

## Philosophy

This monitoring system is a **coach, not a cop**. It's designed to:
- ✅ Catch patterns you might not notice
- ✅ Nudge you toward better habits
- ✅ Provide specific, actionable guidance
- ❌ Not judge or criticize
- ❌ Not spam you with alerts
- ❌ Not replace human judgment

Use it as a mirror to reflect your work patterns, not a boss telling you what to do.
