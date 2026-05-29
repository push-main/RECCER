import os
from dotenv import load_dotenv
import praw

# Load .env
load_dotenv()

def get_reddit_client():
    reddit = praw.Reddit(
        client_id=os.getenv("REDDIT_CLIENT_ID"),
        client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
        username=os.getenv("REDDIT_USERNAME"),
        password=os.getenv("REDDIT_PASSWORD"),
        user_agent=os.getenv("REDDIT_USER_AGENT")
    )
    reddit.read_only = True
    return reddit

if __name__ == "__main__":
    reddit = get_reddit_client()
    print("Reddit client created successfully!")

    subreddit = reddit.subreddit("technology")
    print("Top 2 hot posts:")
    for post in subreddit.hot(limit=2):
        print("-", post.title)
