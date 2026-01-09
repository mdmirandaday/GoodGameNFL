import nflreadpy as nfl
import polars as pl
import pandas as pd
import numpy as np
from datetime import datetime

from pandas.conftest import axis


def calculate_entertainment_score(row):
    # Simple metric: Total points - abs(diff)
    # We want high total points and low difference.
    # Example: 35-34 (Total 69, Diff 1) -> Score 68
    # Example: 10-7 (Total 17, Diff 3) -> Score 14
    # Example: 40-0 (Total 40, Diff 40) -> Score 0
    total_points = row['home_score'] + row['away_score']
    diff = abs(row['home_score'] - row['away_score'])
    return total_points - diff

def post_to_threads(message):
    print("Posting to Threads:")
    print(message)

def main():
    year = nfl.get_current_season()
    print(f"Fetching data for {year} season...")
    
    try:
        schedule = nfl.get_current_week()
    except Exception as e:
        print(f"Error fetching data: {e}")
        return
    if schedule > 0:
        last_week = schedule - 1
    else:
        print("No games played yet this season.")
        return

    print(f"Analyzing Week {last_week}...")

    games = nfl.load_schedules(None)

    # Filter for last week
    games = games.filter(pl.col('week') == last_week)

    print(games)
    if games.shape[0] == 0:
        print(f"No games found for Week {last_week}.")
        return

    # Initialize column with nulls (Polars uses None, not np.nan directly)
    games = games.with_columns(
        pl.lit(None).cast(pl.Int64).alias('entertainment_score')
    )

    # Apply function row-wise (map_elements equivalent to pandas apply)
    games = games.with_columns(
        pl.col('entertainment_score').map_elements(
            calculate_entertainment_score,
            return_dtype=pl.Int64,
            strategy="threading"  # or "thread_local" for performance
        ).alias('entertainment_score')
    )

    # Get the max value first
    max_score = games['entertainment_score'].max()

    # Find first row index with that max value
    best_idx = games['entertainment_score'].to_numpy().argmax()

    # Get the row as dict
    best_game = games.row(best_idx, named=True)

    # Extract values
    home_team = best_game['home_team']
    away_team = best_game['away_team']
    home_score = int(best_game['home_score'])
    away_score = int(best_game['away_score'])

    message = (
        f"🏈 Most Entertaining Game of Week {last_week} 🏈\n\n"
        f"{away_team} {away_score} - {home_team} {home_score}\n\n"
        f"#NFL #Week{last_week} #GoodGameNFL"
    )
    
    post_to_threads(message)

if __name__ == "__main__":
    main()
