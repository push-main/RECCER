import praw
import os
from dotenv import load_dotenv

load_dotenv()

def get_reddit_client():
    try:
        reddit = praw.Reddit(
            client_id=os.getenv("REDDIT_CLIENT_ID"),
            client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
            username=os.getenv("REDDIT_USERNAME"),
            password=os.getenv("REDDIT_PASSWORD"),
            user_agent=os.getenv("REDDIT_USER_AGENT")
        )
        reddit.read_only = True
        return reddit
    except Exception as e:
        print("Failed to create Reddit client:", e)
        return None
