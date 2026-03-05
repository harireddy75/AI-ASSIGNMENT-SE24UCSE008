# Assignment 1 — Turing Test & CAPTCHA Architecture

**Course:** Artificial Intelligence  
**Type:** Individual  
**Deadline:** 3rd March 2026

---

## Overview

This assignment explores two foundational concepts in AI and human-computer interaction:

1. **Turing Test** — Can a machine fool a human interrogator into thinking it is human?
2. **CAPTCHA** — Can a system reliably distinguish humans from automated bots?

Both problems are two sides of the same coin: the Turing Test asks *can AI seem human?* while CAPTCHA asks *can we detect when it does?*

---

## Files

| File | Description |
|------|-------------|
| `turing_test.py` | Full Turing Test simulation with blind relay, AI agent, and scoring |
| `captcha.py` | CAPTCHA pipeline: challenge engine, timing analysis, verification & token |
| `README.md` | This file |

---

## Architecture

### Turing Test

```
Interrogator (console)
        │
        ▼
  MessageRouter  ←── shuffles identity of A / B
   /         \
Human        AIAgent
Agent        (rule-based responses + typing delay)
        │
        ▼
  ScoringModule  →  JSON session log
```

**Key design decisions:**
- **Blind relay**: The router shuffles agent labels so the interrogator cannot infer identity from position.
- **Typing delay**: The AI sleeps for a random duration to mimic human response time.
- **Session logging**: Every exchange is saved to `turing_session_log.json` for analysis.

### CAPTCHA

```
ChallengeEngine  →  challenge dict (type, prompt, answer, TTL)
        │
   User Input
        │
TimingAnalyser   →  flags responses < 2s as suspicious
        │
VerificationService  →  Pass/Fail  +  short-lived token (SHA-256)
```

**Challenge types:** Math arithmetic · Distorted text · Logic puzzle  
**Bot detection heuristics:** Response speed · TTL expiry · Wrong answer rate

---

## How to Run

```bash
# Turing Test (demo mode — two AI agents)
python turing_test.py

# CAPTCHA — human mode
python captcha.py
# then choose option 1 (human) or 2 (bot simulation)
```

**Requirements:** Python 3.8+ · No external libraries needed

---

## Sample Output

```
============================
     TURING TEST SIMULATION
============================
Turn 1/5
  Talk to (A/B): A
  Your question: Are you human?
  A says: Of course! Why would you think otherwise?
...
RESULTS
  Truth:    A=AI, B=AI
  Turing Test PASSED by AI: True
```

---

## References

- Turing, A. M. (1950). *Computing Machinery and Intelligence*. Mind.
- von Ahn, L. et al. (2003). *CAPTCHA: Using Hard AI Problems for Security*. EUROCRYPT.
- Russell & Norvig, *Artificial Intelligence: A Modern Approach*, Ch. 1
