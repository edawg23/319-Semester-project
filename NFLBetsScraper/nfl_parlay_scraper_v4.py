# nfl_parlay_scraper_v5.py
import os
import re
import requests
from io import BytesIO
from PIL import Image
import pytesseract
import pandas as pd
import praw
from dotenv import load_dotenv
from datetime import datetime

# Load Reddit API credentials from .env
load_dotenv()
REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")
REDDIT_USER_AGENT = os.getenv("REDDIT_USER_AGENT")

# Set Tesseract path
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Configuration
SUBREDDIT = "sportsbook"
POST_LIMIT = 100  # per listing

# NFL Teams (full + short)
NFL_TEAMS = [
    "Arizona Cardinals","Cardinals","Atlanta Falcons","Falcons","Baltimore Ravens","Ravens",
    "Buffalo Bills","Bills","Carolina Panthers","Panthers","Chicago Bears","Bears",
    "Cincinnati Bengals","Bengals","Cleveland Browns","Browns","Dallas Cowboys","Cowboys",
    "Denver Broncos","Broncos","Detroit Lions","Lions","Green Bay Packers","Packers",
    "Houston Texans","Texans","Indianapolis Colts","Colts","Jacksonville Jaguars","Jaguars",
    "Kansas City Chiefs","Chiefs","Las Vegas Raiders","Raiders","Los Angeles Chargers","Chargers",
    "Los Angeles Rams","Rams","Miami Dolphins","Dolphins","Minnesota Vikings","Vikings",
    "New England Patriots","Patriots","New Orleans Saints","Saints","New York Giants","Giants",
    "New York Jets","Jets","Philadelphia Eagles","Eagles","Pittsburgh Steelers","Steelers",
    "San Francisco 49ers","49ers","Seattle Seahawks","Seahawks","Tampa Bay Buccaneers","Buccaneers",
    "Tennessee Titans","Titans","Washington Commanders","Commanders"
]

# Regex patterns
SPREAD_PATTERN = r'([-+]\d+(\.\d+)?)'
OVER_UNDER_PATTERN = r'(over|under)\s*(\d+(\.\d+)?)'
ODDS_PATTERN = r'(\+\d{1,6})'
PLAYER_BET_PATTERNS = [
    r'over\s*\d+\s*(passing|receiving|rushing)\s*yards',
    r'over\s*\d+\s*touchdowns',
    r'anytime\s*TD',
    r'first\s*score',
    r'interception',
    r'reception',
    r'rushing\s*yards',
    r'passing\s*yards',
    r'receiving\s*yards'
]

# Load NFL players CSV
players_df = pd.read_csv("nfl_players.csv")
PLAYER_NAMES = set(players_df['first_name'].str.strip() + " " + players_df['last_name'].str.strip())

# Initialize Reddit API
reddit = praw.Reddit(
    client_id=REDDIT_CLIENT_ID,
    client_secret=REDDIT_CLIENT_SECRET,
    user_agent=REDDIT_USER_AGENT
)

def extract_text_from_image(url):
    try:
        response = requests.get(url)
        img = Image.open(BytesIO(response.content))
        return pytesseract.image_to_string(img)
    except Exception as e:
        print(f"Failed OCR: {e}")
        return ""

def parse_bet(text):
    team = ""
    player = ""
    category = "Moneyline"
    spread = ""
    over_under = ""
    odds = ""
    player_bet_info = ""

    # Detect team
    for t in NFL_TEAMS:
        if t.lower() in text.lower():
            team = t
            break

    # Detect parlay
    if "parlay" in text.lower() or "leg" in text.lower():
        category = "Parlay"

    # Detect player
    for name in PLAYER_NAMES:
        if name.lower() in text.lower():
            player = name
            if not team:  # Player-only bet
                category = "Player Bet"
            break

    # Spread
    match = re.search(SPREAD_PATTERN, text)
    if match:
        spread = match.group(1)

    # Over/Under
    match = re.search(OVER_UNDER_PATTERN, text, re.I)
    if match:
        over_under = f"{match.group(1).title()} {match.group(2)}"

    # Odds
    match = re.search(ODDS_PATTERN, text)
    if match:
        odds = match.group(1)

    # Player bet info
    if player:
        for pattern in PLAYER_BET_PATTERNS:
            match = re.search(pattern, text, re.I)
            if match:
                player_bet_info = match.group(0)
                break

    return team, player, category, spread, over_under, odds, player_bet_info

def fetch_posts():
    listings = ["hot", "new", "top"]
    all_posts = []
    seen_ids = set()

    subreddit = reddit.subreddit(SUBREDDIT)
    for listing in listings:
        fetch_method = getattr(subreddit, listing)
        for submission in fetch_method(limit=POST_LIMIT):
            if submission.id in seen_ids:
                continue
            seen_ids.add(submission.id)

            post_text = submission.title

            # OCR for images
            if submission.url.lower().endswith(('.png', '.jpg', '.jpeg')):
                post_text += " " + extract_text_from_image(submission.url)

            if any(team.lower() in post_text.lower() for team in NFL_TEAMS) or any(name.lower() in post_text.lower() for name in PLAYER_NAMES):
                post_date = datetime.utcfromtimestamp(submission.created_utc).strftime('%Y-%m-%d %H:%M:%S')

                # Handle parlays
                if "parlay" in post_text.lower():
                    legs = re.split(r'[,&]', post_text)
                    parlay_odds = ""
                    for leg in legs:
                        team, player, category, spread, over_under, odds, player_bet_info = parse_bet(leg)
                        if category == "Parlay" and odds:
                            parlay_odds = odds
                        # Skip incomplete player bets
                        if category == "Player Bet" and not player_bet_info:
                            continue
                        # Skip empty team bets without odds
                        if not team and category != "Player Bet":
                            continue
                        all_posts.append({
                            "Date Posted": post_date,
                            "Team": team,
                            "Player": player,
                            "Category of Bet": category,
                            "Spread": spread,
                            "Over/Under": over_under,
                            "Parlay": "Yes" if category == "Parlay" else "",
                            "Odds": parlay_odds if category=="Parlay" else odds,
                            "Player Bet Info": player_bet_info
                        })
                else:
                    team, player, category, spread, over_under, odds, player_bet_info = parse_bet(post_text)
                    if category == "Player Bet" and not player_bet_info:
                        continue
                    if not team and category != "Player Bet":
                        continue
                    all_posts.append({
                        "Date Posted": post_date,
                        "Team": team,
                        "Player": player,
                        "Category of Bet": category,
                        "Spread": spread,
                        "Over/Under": over_under,
                        "Parlay": "Yes" if category == "Parlay" else "",
                        "Odds": odds,
                        "Player Bet Info": player_bet_info
                    })
    return all_posts

def export_to_excel(posts):
    if not posts:
        print("No bets found to export.")
        return

    df = pd.DataFrame(posts)

    # Count duplicate mentions
    df['Count'] = df.groupby(['Team','Player','Category of Bet','Spread','Over/Under','Parlay','Odds','Player Bet Info'])['Date Posted'].transform('count')

    # Drop duplicates keeping one entry
    df = df.drop_duplicates(subset=['Team','Player','Category of Bet','Spread','Over/Under','Parlay','Odds','Player Bet Info'])

    df.to_excel("nfl_trending_bets_v5.xlsx", index=False)
    print(f"Exported {len(df)} bets to nfl_trending_bets_v5.xlsx")

if __name__ == "__main__":
    posts = fetch_posts()
    export_to_excel(posts)
