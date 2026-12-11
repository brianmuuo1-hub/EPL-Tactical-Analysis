# EPL 2015/16 Tactical & Opposition Analysis Engine

A performance-analyst style scouting tool that profiles how Premier League teams actually played in 2015/16 — build-up directness, pressing intensity, and attacking threat — instead of raw player totals.

**Core question:** given an upcoming opponent, how do they build up, how hard do they press, and where is the threat?
Example brief: *“We're playing Leicester next week. How do they score, how do they build up, where are they vulnerable?”*

## Run it

```powershell
pip install -r requirements.txt
python -X utf8 tactical_features.py   # -> data/processed/team_tactics.csv (20 teams)
streamlit run app/streamlit_app.py
```

> Use `-X utf8` (or `PYTHONUTF8=1`) on Windows so accented names render correctly in console output. CSVs are written `utf-8-sig`.

## Pipeline

1. **Ingest (shared cache):** StatsBomb Open Data events/matches for EPL 2015/16 (380 matches, ~1.31M events) cached in `data/raw/` (gitignored). If empty, re-run the ingest step from the companion scouting repo.
2. **Features (`tactical_features.py`):** per match-team aggregates → season profiles:
   - Build-up: passes, completion %, progressive passes/carries, long-ball share (≥35m).
   - Pressing: pressures, pressures in final third (x≥80).
   - Threat: non-penalty shots, xG per match.
   - Defensive actions: tackles + interceptions.
3. **App (`app/streamlit_app.py`):** tactical style scatter (possession vs pressing, bubble = xG), season profile table, style extremes (most direct / most possession-based).

## Findings snapshot

- **Leicester City (champions):** most direct profile among top xG teams — fewest passes in the top group (397/game), 68% completion, yet highest xG/game (1.74). Classic counter-attacking identity.
- **Arsenal / Man City:** possession-based (598/588 passes, ~81% completion) with high progressive pass volumes.
- **Liverpool / Tottenham:** highest pressing volumes (172 / 158 pressures per match).

## Limitations

- One season/league (EPL 2015/16, StatsBomb Open Data CC BY-NC-SA 4.0); no tracking/video sync.
- Event-data only: no freeze frames, so off-ball positioning and true PPDA denominators are approximated.
- Season averages hide match-state and opponent effects; a per-match dossier is the natural next step.
- Not affiliated with the Premier League or any club.

## Next

- Per-possession clustering (short build-up / progressive / long ball / counter) once StatsBomb possession ids are retained in ingest.
- Opposition dossier generator: pick two teams → pitch maps + tactical notes.
- Second season (2016/17) for year-to-year style stability.
