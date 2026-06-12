# FIFA World Cup 2026 — Subscribable Calendar

All 104 matches. Titles like `Group A: 🇲🇽 Mexico vs 🇿🇦 South Africa`.
Knockout placeholders (`Round of 32: 2A vs 2B`) fill in with real teams as
rounds complete — subscribers get the update automatically.

## One-time setup (~5 minutes)

1. Create a **public** GitHub repository (e.g. `worldcup-2026-calendar`).
2. Upload `FIFA_World_Cup_2026.ics` (keep `build_ics.py` and this README in
   the repo too — they're your regeneration kit).
3. Enable Pages: repo **Settings → Pages → Source: Deploy from a branch →
   Branch: main, folder: / (root) → Save**.
4. Your calendar URL is:
   `https://<your-username>.github.io/worldcup-2026-calendar/FIFA_World_Cup_2026.ics`
   (Open it in a browser to confirm it downloads before subscribing.)
   'https://tinyurl.com/WorldCup-2026-Cal'

## Subscribe (don't import)

- **Google Calendar:** Settings → Add calendar → **From URL** → paste the URL.
- **Apple Calendar:** File → **New Calendar Subscription** → paste URL →
  set Auto-refresh to "Every hour."
- **Outlook:** Add calendar → **Subscribe from web** → paste URL.

If you previously *imported* the file, delete that copy (or the dedicated
calendar it lives in) first to avoid duplicates.

## Updating when fixtures are known

There are only ~4 update moments: after the group stage (June 27), Round of
32 (July 3), Round of 16 (July 7), and quarterfinals (July 11).

Each time:
1. Ask Claude: *"Regenerate my World Cup calendar with the latest results —
   here's my build_ics.py"* (attach the script, or just the .ics). Claude
   looks up the bracket and returns an updated file. Two rules the
   regeneration must follow (both noted in the script header):
   - **Keep the same UIDs** (`wc2026-match-73@claude.ai` etc.)
   - **Increment SEQUENCE** on any changed event (currently 1 → next is 2)
2. Replace `FIFA_World_Cup_2026.ics` in the repo (GitHub web UI: open the
   file → pencil icon → paste new contents → Commit).
3. Done. Subscribers update automatically.

## Refresh timing (expectations)

You can't force calendar apps to re-fetch. Typical lag after you commit:
- Google: ~12–24 hours
- Apple: per your subscription setting (down to 5 min)
- Outlook: every few hours

So commit updates promptly after each round ends and the bracket will be
populated well before the next round kicks off (every round has at least a
1-day gap).

## What's in each event

Title (stage + teams with flags), stadium/city/country, kickoff (stored in
UTC — displays in each subscriber's local time, with Pacific spelled out in
the description), English TV/streaming (FOX/FS1, FOX One & FOX Sports App),
Spanish (Telemundo/Universo, Peacock), SiriusXM channel (83, or 83/157 for
simultaneous kickoffs), Fútbol de Primera Spanish radio, and a 15-minute
reminder.
