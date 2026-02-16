# Product Decision Frameworks for Solo Founders

## Red Flags in Decision Patterns

### High Churn / Rapid Reversals
- **Pattern**: Multiple decisions made and reversed within minutes/hours
- **Problem**: Reactive rather than deliberate thinking
- **Impact**: Team confusion, wasted implementation effort, erosion of confidence
- **Guidance**: Implement a "cooling off" period before finalizing decisions. Sleep on architectural choices.

### Chronic Deferral
- **Pattern**: Consistent use of "decide later", "TODO", "postpone"
- **Problem**: Analysis paralysis, blocked progress, accumulating technical debt
- **Impact**: Project stagnation, missed market windows, team frustration
- **Guidance**: Use decision forcing functions - set explicit deadlines, commit to experiments with reversal plans

### Decision Debt
- **Pattern**: Growing backlog of undecided items
- **Problem**: Like technical debt, decision debt compounds over time
- **Impact**: Architecture becomes incoherent, features conflict, team velocity drops
- **Guidance**: Track decision debt explicitly, prioritize clearing it quarterly

### Temporal Hedging
- **Pattern**: Frequent use of "for now", "temporarily", "current"
- **Problem**: Signals low confidence, creates maintenance burden, team hesitancy
- **Impact**: Code becomes hard to maintain, unclear what's "real" vs placeholder
- **Guidance**: Either commit fully or explicitly mark as experiment with success criteria

## Decision Quality Framework

### Good Decisions Have:
1. **Clear rationale** - Why this choice over alternatives?
2. **Defined scope** - What does this decision cover and not cover?
3. **Success criteria** - How will we know if this was right?
4. **Reversal cost** - How hard would it be to change our mind?
5. **Timeline** - When do we need to revisit this?

### Decision Types (Reversibility)

#### Type 1: One-way Doors (Hard to reverse)
- Database choice for core data model
- Programming language for backend
- Cloud provider lock-in decisions
- **Strategy**: Go slow, gather data, involve experts, document extensively

#### Type 2: Two-way Doors (Easy to reverse)
- UI framework choice (can be swapped)
- Feature prioritization
- Marketing messaging
- **Strategy**: Decide fast, experiment, iterate based on data

## Solo Founder Strategic Guidance

### Velocity Over Perfection
- As a solo founder, execution speed is your competitive advantage
- Perfect decisions take too long - good enough decisions with fast iteration beat analysis paralysis
- Default to Type 2 (reversible) thinking unless you're clearly facing a Type 1 decision

### Decision Budgets
- You have limited mental bandwidth - don't waste it on low-impact decisions
- **High-impact decisions** (5% of decisions, 95% of impact): Database architecture, core tech stack, business model
- **Low-impact decisions** (95% of decisions, 5% of impact): Button colors, folder structure, variable naming
- Automate/delegate/randomize the low-impact ones

### The 10-10-10 Rule
When stuck on a decision, ask:
- How will I feel about this in 10 minutes?
- How will I feel about this in 10 months?
- How will I feel about this in 10 years?

If it only matters in 10 minutes, decide fast and move on.

### Prevent Decision Fatigue
- Make important decisions in the morning when mental energy is high
- Create decision frameworks/principles so you don't re-decide the same things
- Batch similar decisions together
- Automate recurring decisions with rules

## Decision Documentation Best Practices

### Architecture Decision Records (ADRs)
Simple template for documenting decisions:

```
# Decision: [Short title]
Date: YYYY-MM-DD
Status: [Proposed | Accepted | Deprecated | Superseded]

## Context
What's the situation we're facing?

## Decision
What are we doing?

## Alternatives Considered
What else did we think about?

## Consequences
What are the trade-offs? What becomes easier/harder?
```

### Decision Log
Maintain a simple decision.md with:
- What was decided
- When
- Why
- Review date (if applicable)

## Proactive Monitoring Strategies

### Weekly Decision Review
- How many decisions did I make?
- How many did I defer?
- How many did I reverse?
- **Red flag**: More reversals than new decisions

### Decision Velocity
- Time from "need to decide" to "decided"
- Track this for major decisions
- **Target**: <1 week for Type 2, <1 month for Type 1

### Commitment Confidence
After making a decision, rate your confidence 1-10
- **1-4**: High risk of reversal, might need more data
- **5-7**: Comfortable but watching for signals
- **8-10**: High confidence, committed

Track confidence over time - rising confidence = good validation

## Strategic Guidance Triggers

### When to Send Proactive Guidance

**High churn detected**:
> "I noticed 3 decisions reversed in the last 24h. Consider: Are you rushing decisions before fully thinking them through? Try the 24-hour rule for non-urgent choices."

**Chronic deferral pattern**:
> "5 decisions deferred this week with no resolution timeline. Suggestion: Pick your top 3, set a decision deadline for each (use forcing functions), commit to deciding by then even if imperfect."

**Decision stagnation**:
> "No major decisions made in 2 weeks, but 8 TODOs added. Possible paralysis. Try: Pick the smallest decision, flip a coin if truly stuck, observe what happens."

**Good decision hygiene**:
> "Nice! Clear decision on X with rationale. This will serve you well when revisiting later."

## Key Principles for Solo Founders

1. **Bias toward action** - In ambiguity, a good decision now beats a perfect decision later
2. **Explicit over implicit** - Write it down, make it clear, future-you will thank you
3. **Reversibility awareness** - Know which doors lock behind you
4. **Confidence tracking** - Low confidence decisions need revisit triggers
5. **Decision budgets** - Spend your limited decision-making energy wisely
