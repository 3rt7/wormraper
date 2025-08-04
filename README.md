# wormraper

wormraper (raper comes from scraper) is a Telegram bot that can *potentially* download any link that you provide, using **yt-dlp** (thanks to its developers, most of the work is done by yt-dlp) under the hood.

## How To Install
Create a virtual environment, On linux-based systems you can use:

```py
python3 -m venv .venv
source .venv/bin/activate
```

Then use `pip` to install the requirements.

```py
pip install -r requirements.txt
```

***NOTE*** that you need to talk to @botfather and get your bot running. It gives you a key that you need to store it on `.env` file in the same directory as the project.
