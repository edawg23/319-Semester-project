## NFL Parlay Scraper ##


This Python program scrapes NFL betting posts from the r/sportsbook subreddit, extracts team and player bets (including parlays, spreads, over/under), and exports the results to a clean Excel spreadsheet.

All necessary files should be in the same folder: the Python script, nfl_players.csv, .env, and any supporting files.


## Features ##


Scrapes hot, new, and top posts from r/sportsbook.

Extracts text from images using Tesseract OCR.

Detects NFL teams, players, and bet types.

Handles parlays, keeping related bets together.

Exports results to Excel with these columns:

Column	Description
Date Posted	When the post was published on Reddit
Team	NFL team (if applicable)
Player	Player name (if applicable)
Moneyline	Team moneyline odds
Spread	Spread value (team bets only)
Over/Under	Over/Under value (team bets only)
Parlay Indicator	"Yes" if part of a parlay
Player Bet Info	Additional info for player bets (e.g., passing touchdowns)
Count	Number of mentions of the same bet


## Requirements ##


Python 3.8+

Tesseract OCR for Windows: Download link

Install and note the path (e.g., C:\Program Files\Tesseract-OCR\tesseract.exe)

Update the path in the script if different:

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


## Python libraries: ##


pip install pandas praw python-dotenv pytesseract pillow requests openpyxl


.env file with your Reddit API credentials:

REDDIT_CLIENT_ID=your_client_id
REDDIT_CLIENT_SECRET=your_client_secret
REDDIT_USER_AGENT=your_user_agent


nfl_players.csv containing NFL players:

first_name,last_name,team
Josh,Allen,Buffalo Bills
...


## Setup ##


Ensure all files (nfl_parlay_scraper_v4.py, nfl_players.csv, .env) are in the same folder.

Verify Tesseract OCR path in the script.

Install required Python libraries (see above).


## Running the Program ##


Open a terminal or PowerShell in the folder containing the script.

Run:

python nfl_parlay_scraper_v4.py


The program will scrape posts, parse bets, and save results to:

nfl_trending_bets.xlsx


## Notes ##


Player bets are extracted from post titles or images. If no details are available, the bet will be skipped in the spreadsheet.

Duplicate posts are avoided using post IDs.

OCR may take longer if posts contain large images.

Only bets with complete data are exported to improve readability