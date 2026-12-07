# ClauseGuard

Upload one contract (offer letter, rental agreement, freelance contract). Get a safe-to-sign score,
the risky clauses marked in the text, the money you could lose, your deadlines, and a negotiation pack.

## Run it
```bash
pip install --upgrade pip
pip install -r requirements.txt
cd backend
uvicorn app.main:app --reload
```
Open http://localhost:8000. Use the sample contracts on the home page to try it straight away.

Optional AI check: set `ANTHROPIC_API_KEY` (and optionally `CLAUDE_MODEL`) before starting.
The AI may only add flags whose quote appears word for word in your contract; anything else is dropped.

## The 8 Novelty Features

1. **Personalized Risk Profile**
   - Choose priorities such as *Avoiding surprise fees*, *Right to cancel*, *Work ownership & IP*, *Fair workload*, *Career mobility*, or *Bilateral terms*.
   - Contract risks and changes are dynamically re-weighted and re-ranked according to your priorities, with matching issues badged (`🎯 Priority for You`) and surfaced at the top.
   - Preset profiles included: *Zero Surprise Costs*, *Right to Cancel & Leave*, *Freelancer Guard*, *Tenant Rights*, and *Career Mobility*.

2. **“What Changed for Me?” Summary (Role-Based Version Comparison)**
   - Turns detailed contract revisions into an executive summary tailored to your role (*Tenant*, *Freelancer*, *Employee*, or *Vendor*).
   - Classifies changes into **🟢 Favorable (+)**, **🔴 Unfavorable / New Risks (-)**, and **⚪ Neutral / Administrative (•)** with an executive takeaway.

3. **Evidence-Backed Explanations**
   - For every risk warning, view exact quoted snippets in sentence context, statutory references (e.g. Section 27 Indian Contract Act 1872 on non-compete, Model Tenancy Act), and market benchmark standards.
   - In version comparisons, side-by-side evidence diffs show exact old and new text triggering the shift in legal effect.

4. **Uncertainty Indicators**
   - Detects subjective standards, discretionary loopholes (`sole discretion`, `reasonable satisfaction`), unattached external policies (`company handbook`), and undefined timeframes (`reasonable time`, `from time to time`).
   - Assigns confidence ratings (`High Confidence`, `Moderate`, `Needs Closer Look`) with actionable advice on what to verify before signing.

5. **Negotiation Suggestions**
   - Provides diplomatic questions to raise with the counterparty.
   - Includes persuasive commercial talking points and rationale.
   - Offers tiered counter-wording: **Primary Ideal Wording** and a pragmatic **Fallback Compromise** if they push back, with one-click copy buttons.

6. **Clause Dependency Alerts**
   - Automatically maps and flags cross-clause interactions (e.g. *Termination notice interacting with Auto-Renewal deadline*, *Lock-in period controlling Security Deposit refund*, *Payment terms conflicting with immediate IP transfer*).
   - Clickable dependency pills let you navigate and flash connected clauses.

7. **Contract Change Timeline & Version History**
   - Preserves version history across negotiation rounds (Version 1 ➔ Version 2 ➔ Version 3).
   - Tracks safe-to-sign score progression over time (e.g. 42 ➔ 71 ➔ 88).
   - Features a **Key Terms Evolution Table** comparing notice, lock-in, service bonds, non-competes, and deposit terms across versions, plus a one-click side-by-side version comparator.

8. **Regional Language Support (Simpler English, Hindi, Punjabi)**
   - Explains contract clauses, risk warnings, and negotiation guidance in:
     - **Simpler English** (plain conversational 8th-grade English, free of legalese)
     - **हिन्दी (Hindi)** (clear Devanagari legal explanations and terminology)
     - **ਪੰਜਾਬੀ (Punjabi)** (clear Gurmukhi legal explanations and terminology)
   - Available via global language toggle and per-clause "Regional Explain" cards.

## Layout
```
backend/app/
  analysis.py     Review engine: findings, score, red lines, money, deadlines, negotiation pack
  clauses.py      Clause splitter, header parser, tagger, and contract type detector
  comparator.py   Version comparison engine, role-based "What changed for me?", evidence diffs
  db.py           SQLite store: contracts, version threads, redlines, and profiles
  dependencies.py Cross-clause dependency detector (Termination/Renewal, Lock-in/Deposit, IP/Pay)
  evidence.py     Evidence builder: quotes, contextual snippets, statutory & market benchmarks
  export.py       Negotiation pack Word document (.docx) builder
  extract.py      PDF / DOCX / text extractor and cleaner
  facts.py        Quantitative facts extractor: notice days, amounts, deadlines, and dates
  languages.py    Regional language support: Simpler English, Hindi (हिन्दी), Punjabi (ਪੰਜਾਬੀ)
  llm.py          Optional Anthropic Claude second opinion
  main.py         FastAPI endpoints and static frontend mounting
  negotiation.py  Negotiation playbook: diplomatic questions, talking points, counter-wording
  profiles.py     Personalized risk profiles, priority dimensions, and dynamic re-ranking
  rules.py        Risk rules and fact definitions
  uncertainty.py  Uncertainty engine: ambiguous phrasing, unattached schedules, discretion checks

frontend/
  index.html      Main web page shell
  style.css       Theme, design system, timeline, diffs, and responsive layout
  app.js          Client application, routing, and interactive UI (no build step)

data/
  sample_contracts/  Example contracts (offer letters, rental agreements, freelance contracts)
  expected.json      Benchmark expected planted risks for accuracy validation

tests/
  run_accuracy.py          Scores detection engine against planted risks (100% recall & precision)
  test_novelty_features.py Unit tests validating all 8 novelty features
  test_api_handlers.py     Direct API handler integration tests for FastAPI
```

## Running Tests
```bash
# Accuracy benchmark against planted risks
python tests/run_accuracy.py

# Novelty features test suite
python tests/test_novelty_features.py

# API handler integration test suite
python tests/test_api_handlers.py
```
