# ∑ CogniMath — Adaptive Math Misconception & Bayesian Mastery Engine
https://github.com/bismac707/cognitive-adaptive-engine.git

**CogniMath** is an intelligent EdTech diagnostic engine that goes beyond binary right/wrong grading. It combines **Computer Algebra (`SymPy`)** to pinpoint exact conceptual errors in student algebraic expressions with **Bayesian Knowledge Tracing (BKT)** to dynamically estimate skill mastery and adapt question selection in real time.

## System Architecture

```mermaid
flowchart LR
    A[Student Input] --> B[SymPy AST Parser]
    B --> C{Symbolic Equivalence?}
    C -- Yes --> D[Verified Mastery Signal]
    C -- No --> E[Misconception Signature Matcher]
    E --> F[Targeted Remediation Hint]
    D & E --> G[Bayesian Knowledge Tracer]
    G --> H[Posterior P_Ln Update]
    H --> I[Adaptive Next-Question Selector]
