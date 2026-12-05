# Rules for agents working here

- Low verbosity: in code, comments, docs and replies.
- Simple code: plain functions, no classes unless needed, no abstractions "for later". If a beginner can't follow it, rewrite it.
- Every new technical decision gets a short entry in `DECISIONS.md` (what, why, rejected) in the same commit.
- Commit straight to `main`. No branches.
- Never add workflow files or prompts copied from paid services.
- Paid-service outputs are for the final comparison only: never use them as inputs, references, prompt-tuning targets or training data (DECISIONS #25).
