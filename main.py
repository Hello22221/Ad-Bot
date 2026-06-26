import os
import sys
import time
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# --- CONFIGURATION ---
# 1. Put your app's actual backend/website URL here
API_URL = "INSERT_YOUR_API_URL_HERE" 

# 2. Set your cooldown time (10 seconds as planned)
COOLDOWN_SECONDS = 10 

# 3. List your channels in the exact order you want them processed
CHANNEL_CATEGORIES = {
    "1433956719523795046": "Advertising",
    "1433956719523795047": "Advertising",
    "1544956719523795088": "Hiring",
    "1655956719523795111": "Selling"
}

# 4. Put your exact customized text inside these quotes
MESSAGES_BY_CATEGORY = {
    "Advertising": "INSERT_YOUR_ADVERTISING_MESSAGE_HERE",
    "Hiring": "INSERT_YOUR_HIRING_MESSAGE_HERE",
    "Selling": "INSERT_YOUR_SELLING_MESSAGE_HERE"
}
# ---------------------

USER_TOKEN = os.getenv("MY_APP_TOKEN")

if not USER_TOKEN:
    print("CRITICAL ERROR: 'MY_APP_TOKEN' environment variable is missing!")
    sys.exit(1)

def create_robust_session():
    session = requests.Session()
    retries = Retry(total=3, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
    session.mount('https://', HTTPAdapter(max_retries=retries))
    session.mount('http://', HTTPAdapter(max_retries=retries))
    return session

def send_message(session, channel_id, category):
    message_content = MESSAGES_BY_CATEGORY.get(category)

    if not message_content or "INSERT_YOUR" in message_content:
        print(f"Skipping Channel {channel_id}: Message content has not been set yet.")
        return False

    url = f"{API_URL}/channels/{channel_id}/messages"
    headers = {
        "Authorization": f"Bearer {USER_TOKEN}",
        "Content-Type": "application/json",
        "User-Agent": "MyCustomApp-WebClient/1.0 (Deploy Trigger)"
    }
    payload = {"content": message_content}

    try:
        response = session.post(url, json=payload, headers=headers, timeout=10)
        if response.status_code in [200, 201]:
            print(f"Success [{category}]: Sent to Channel {channel_id}")
            return True
        else:
            print(f"Failed [{category}] for Channel {channel_id}. Status: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"Critical network error on Channel {channel_id}: {e}")
        return False

def main():
    if API_URL == "INSERT_YOUR_API_URL_HERE":
        print("CRITICAL ERROR: Please replace 'INSERT_YOUR_API_URL_HERE' with your actual backend URL.")
        sys.exit(1)

    print(f"Triggering categorized deploy broadcast (Cooldown: {COOLDOWN_SECONDS}s)...")

    http_session = create_robust_session()
    channels = list(CHANNEL_CATEGORIES.items())

    for index, (channel_id, category) in enumerate(channels):
        send_message(http_session, channel_id, category)

        if index < len(channels) - 1:
            print(f"Waiting {COOLDOWN_SECONDS} seconds before sending the next message...")
            time.sleep(COOLDOWN_SECONDS)

    print("All categorized channels processed.")

if __name__ == "__main__":
    main()
