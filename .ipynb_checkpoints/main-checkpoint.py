import nflreadpy as nfl
import polars as pl
import pandas as pd
import numpy as np
from datetime import datetime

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
        last_week = None
        print("No games played yet this season.")
        return

    print(f"Analyzing Week {last_week}...")

    season_games = nfl.load_schedules(None)

    weekly_games = (season_games['week'] == last_week)

    if weekly_games.shape[0] == 0:
        print(f"No games found for Week {last_week}.")
        return

    # Calculate entertainment score
    weekly_games['entertainment_score'] = [np.nan]*len(weekly_games)
    weekly_games['entertainment_score'].apply(calculate_entertainment_score)

    # Find the best game
    best_game = weekly_games.loc[weekly_games['entertainment_score'].idxmax()]
    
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
