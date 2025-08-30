import os
import requests
from dotenv import load_dotenv
import concurrent.futures
load_dotenv()
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
YOUTUBE_COMMENTS_URL = "https://www.googleapis.com/youtube/v3/commentThreads"

def search_youtube_videos(query, max_results=5):
    params = {
        "key": YOUTUBE_API_KEY,
        "part": "snippet",
        "q": query,
        "type": "video",
        "maxResults": max_results
    }
    response = requests.get(YOUTUBE_SEARCH_URL, params=params)
    data = response.json()
    return [item["id"]["videoId"] for item in data.get("items", [])]

def fetch_youtube_comment_threads(video_id, top_n=5):
    params = {
        "key": YOUTUBE_API_KEY,
        "part": "snippet,replies",
        "videoId": video_id,
        "maxResults": top_n,
        "order": "relevance",  # Top comments first
        "textFormat": "plainText"
    }
    response = requests.get(YOUTUBE_COMMENTS_URL, params=params)
    return response.json().get("items", [])

def format_youtube_threads(comment_threads, video_title):
    formatted = []
    for item in comment_threads:
        top_comment = item["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
        replies = []
        for reply in item.get("replies", {}).get("comments", []):
            replies.append(reply["snippet"]["textDisplay"])

        # Wrap in a Reddit-like structure
        comment_object = type("Comment", (), {})()
        comment_object.body = top_comment
        comment_object.replies = [type("Reply", (), {"body": r}) for r in replies]
        
        formatted.append({
            "title": video_title,
            "top_comment": comment_object
        })
    return formatted
def fetch_youtube_video_thread(video_id, comment_limit=5):
    """
    Fetch comments for a single YouTube video (in a threaded way).
    """
    try:
        threads = fetch_youtube_comment_threads(video_id, top_n=comment_limit)
        video_title = f"https://youtube.com/watch?v={video_id}"
        formatted = format_youtube_threads(threads, video_title)
        return formatted
    except Exception as e:
        print(f"[ERROR] YouTube video {video_id} failed: {e}")
        return []
    
def fetch_youtube_threads_threaded(query, video_limit=3, comment_limit=5):
    """
    Fetch YouTube comment threads in parallel using ThreadPoolExecutor.
    """
    all_threads = []
    video_ids = search_youtube_videos(query, max_results=video_limit)
    
    with concurrent.futures.ThreadPoolExecutor() as executor:
        future_to_video = {
            executor.submit(fetch_youtube_video_thread, video_id, comment_limit): video_id
            for video_id in video_ids
        }

        for future in concurrent.futures.as_completed(future_to_video):
            video_id = future_to_video[future]
            try:
                threads = future.result()
                all_threads.extend(threads)
            except Exception as exc:
                print(f"[ERROR] YouTube thread fetching for video {video_id} failed: {exc}")
    
    return all_threads
