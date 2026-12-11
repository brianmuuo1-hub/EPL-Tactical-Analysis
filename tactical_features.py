"""Build match-level and team-level tactical profile from raw event data.

Usage: python tactical_features.py
Writes to data/processed/: team_tactics.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"


def build():
    print("Loading raw events and matches...")
    e = pd.read_pickle(RAW / "events.pkl")
    m = pd.read_pickle(RAW / "matches.pkl")

    print(f"Loaded {len(e):,} events across {len(m)} matches.")

    # Filter out null team/player events if needed
    e = e[e["team"].notna()].copy()

    # Define key tactical indicators per event
    is_pass = e["type"] == "Pass"
    pass_ok = is_pass & (e["pass_outcome"].isna())
    prog_pass = pass_ok & (e["pass_end_location_x"] > e["location_x"] + 10) & (e["location_x"] >= 48)
    long_ball = pass_ok & (e["pass_length"] >= 35)

    is_carry = e["type"] == "Carry"
    prog_carry = is_carry & (e["carry_end_location_x"] > e["location_x"] + 10) & (e["location_x"] >= 48)

    is_pressure = e["type"] == "Pressure"
    high_pressure = is_pressure & (e["location_x"] >= 80)

    is_shot = e["type"] == "Shot"
    np_shot = is_shot & (e["shot_type"] != "Penalty")

    tackle = (e["type"] == "Duel") & (e["duel_type"] == "Tackle")
    interception = e["type"] == "Interception"

    # Aggregate by match and team
    e["is_pass"] = is_pass
    e["pass_ok"] = pass_ok
    e["prog_pass"] = prog_pass
    e["long_ball"] = long_ball
    e["is_carry"] = is_carry
    e["prog_carry"] = prog_carry
    e["is_pressure"] = is_pressure
    e["high_pressure"] = high_pressure
    e["np_shot"] = np_shot
    e["tackle"] = tackle
    e["interception"] = interception

    grouped = e.groupby(["match_id", "team"]).agg(
        passes=("is_pass", "sum"),
        passes_completed=("pass_ok", "sum"),
        progressive_passes=("prog_pass", "sum"),
        long_balls=("long_ball", "sum"),
        carries=("is_carry", "sum"),
        progressive_carries=("prog_carry", "sum"),
        pressures=("is_pressure", "sum"),
        pressures_att_third=("high_pressure", "sum"),
        shots=("np_shot", "sum"),
        xg=("shot_statsbomb_xg", "sum"),
        tackles=("tackle", "sum"),
        interceptions=("interception", "sum"),
    ).reset_index()

    # Compute per-match team style metrics
    grouped["pass_completion_pct"] = grouped["passes_completed"] / grouped["passes"].replace(0, np.nan)
    grouped["long_ball_pct"] = grouped["long_balls"] / grouped["passes"].replace(0, np.nan)
    grouped["prog_pass_share"] = grouped["progressive_passes"] / grouped["passes"].replace(0, np.nan)

    # Season team summary
    grouped["tackles_ints"] = grouped["tackles"] + grouped["interceptions"]
    team_season = grouped.groupby("team").agg(
        matches=("match_id", "count"),
        avg_passes=("passes", "mean"),
        pass_completion=("pass_completion_pct", "mean"),
        avg_long_ball_pct=("long_ball_pct", "mean"),
        avg_prog_passes=("progressive_passes", "mean"),
        avg_prog_carries=("progressive_carries", "mean"),
        avg_pressures=("pressures", "mean"),
        avg_high_pressures=("pressures_att_third", "mean"),
        avg_shots=("shots", "mean"),
        avg_xg=("xg", "mean"),
        avg_tackles_ints=("tackles_ints", "mean"),
    ).reset_index()

    OUT.mkdir(parents=True, exist_ok=True)
    team_season.to_csv(OUT / "team_tactics.csv", index=False, encoding="utf-8-sig")
    print(f"Wrote team tactics profile for {len(team_season)} teams -> {OUT / 'team_tactics.csv'}")
    print(team_season.sort_values("avg_xg", ascending=False).to_string(index=False))


def main():
    build()


if __name__ == "__main__":
    main()
