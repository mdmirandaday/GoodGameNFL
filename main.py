import nflreadpy as nfl
import polars as pl

def calculate_entertainment_rating(row: dict) -> int:

    # We want high total points and low difference.
    diff = abs(row["home_score"] - row["away_score"])
    rating = row["total"] / 2 - diff

    # Overtime games get a huge bonus.
    if row["overtime"] == 1:
        rating = rating + 100

    # Div games get a small bonus.
    if row["div_game"] == 1:
        rating = rating + 10

    # Below freezing gets a small bonus.
    temp = int(99 if row["temp"] is None else row["temp"])
    if (temp < 32) & (row["roof"] != ("closed" or "dome")):
        rating = rating + 10
    print(row["home_team"], row["away_team"], row["home_score"], row["away_score"], row["total"], row["overtime"],
          row["div_game"], row["temp"], row["roof"], rating)
    return rating

def post_to_threads(message):
    #TODO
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
    games = games.filter(pl.col("week") == last_week)

    if games.shape[0] == 0:
        print(f"No games found for Week {last_week}.")
        return

    # Initialize column with nulls
    games = games.with_columns(
        pl.lit(None).cast(pl.Float64).alias("entertainment_rating")
    )
    print("Home, Away, Home Score, Away Score, Total, Overtime, Div Game, Temp, Roof, Entertainment Rating")
    # Apply function row-wise
    games = games.with_columns(
        pl.struct(pl.all()).map_elements(
            calculate_entertainment_rating,
            return_dtype=pl.Float64,
        ).alias("entertainment_rating")
    )

    # Get the max value first
    max_score = games["entertainment_rating"].max()

    # Find first row index with that max value
    best_idx = games["entertainment_rating"].to_numpy().argmax()

    # Get the row as dict
    best_game = games.row(best_idx, named=True)

    # Extract values
    home_team = best_game["home_team"]
    away_team = best_game["away_team"]

    message = (
        f"🏈 Most entertaining game of Week {last_week}, {year}-{year+1} Season 🏈\n\n"
        f"{away_team} - {home_team}\n\n"
        f"#NFL #Week{last_week} #GoodGameNFL"
    )
    
    post_to_threads(message)

if __name__ == "__main__":
    main()
