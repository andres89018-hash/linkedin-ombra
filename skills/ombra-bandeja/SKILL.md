---
name: ombra-bandeja
description: >
  ES: Prioriza respuestas a comentarios en posts propios, clasifica DMs entrantes con python run.py triage-dms y redacta seguimientos 1-a-1 éticos sin spam.
  EN: Prioritizes replies on the user's own posts, triages incoming DMs with python run.py triage-dms, and drafts ethical 1-to-1 outreach and follow-ups without spam.
---

# ombra-bandeja

Si no existe `ombra-workspace/ombra.json`, ejecuta primero `python run.py init --interactive` y avisa al usuario.

Turn LinkedIn engagement into real conversations by prioritizing replies on your own posts, triaging incoming DMs, and drafting ethical 1-to-1 follow-ups.

## Rules

1. **Own-post replies first**: Prioritize replying to thoughtful comments on the user's recent posts before cold outreach.
2. **Ethical 1-to-1 only**: Never write deceptive bait, fake familiarity, or mass-blast pitch-slap DMs. Every message must be genuinely relevant to the recipient.
3. **La Sombra No Inventa**: Never fabricate shared connections, fake compliments, or unverified results. Use `[FALTA_EVIDENCIA: ...]` if a referenced proof is missing.
4. **Zero AI slop**: Zero em-dashes, zero pushy sales clichés, concise plain-text messages suited for mobile reading.
5. **95% / 5% split**: Prepare prioritized replies and DM drafts locally; the user reviews and sends each message manually.

## Step-by-Step Workflow

1. **Own-post comment replies**:
   - Review comments received on the user's recent posts.
   - Rank by priority: (a) target ICP / decision-makers, (b) technical or substantive questions, (c) peers and allies.
   - Draft concise, thoughtful replies that continue the dialogue naturally.
2. **Incoming DM triage**:
   - Export or paste incoming DMs into `ombra-workspace/bandeja/` (JSON or CSV/Markdown as expected by the CLI).
   - Run the DM triage command:
     ```bash
     python run.py triage-dms ombra-workspace/bandeja/<dms-file>
     ```
   - Review the prioritized buckets (for example: high-intent lead, strategic ally, informational, low-priority/spam).
3. **1-to-1 follow-ups and ethical outreach**:
   - For high-intent or warm threads, draft short 1-to-1 replies (2 to 4 sentences) with a clear, low-friction next step (a question, a resource, or an optional call link only when earned).
4. **Summary**:
   - Present a clean action queue ordered by impact so the user can clear their inbox in 10 to 15 minutes.

## Completion Checklist

- [ ] Own-post comments prioritized and replies drafted.
- [ ] `python run.py triage-dms` executed on incoming DMs.
- [ ] High-priority threads have concise, ethical 1-to-1 drafts.
- [ ] Zero spammy pitch-slaps, zero em-dashes, zero invented facts.
- [ ] User has a clear copy-paste queue for manual sending.
