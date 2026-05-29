import concurrent.futures
from reddit_client import get_reddit_client
import time

reddit = get_reddit_client()

def fetch_reddit_thread(query, post_limit=10, comment_limit=5, reply_limit=3, delay=1.0):
    """
    Fetch Reddit posts and comments using thread pool.
    """
    try:
        search_results = reddit.subreddit("all").search(query, sort="relevance", limit=post_limit)
        threads = []
        for post in search_results:
            post.comments.replace_more(limit=0)
            top_comments = sorted(post.comments, key=lambda c: c.score, reverse=True)[:comment_limit]
            
            for top_comment in top_comments:
                if hasattr(top_comment, 'body'):
                    replies = []
                    for reply in top_comment.replies[:reply_limit]:
                        if hasattr(reply, 'body'):
                            replies.append(reply)
                    
                    threads.append({
                        "title": post.title,
                        "top_comment": top_comment,
                        "replies": replies
                    })

        return threads
    except Exception as e:
        print(f"[ERROR] Failed to process Reddit query {query}: {e}")
        return []
    
def fetch_reddit_threads_threaded(queries, post_limit=3, comment_limit=3, reply_limit=2, delay=1.0):
    """
    Fetch Reddit threads in parallel using ThreadPoolExecutor.
    """
    all_threads = []
    
    with concurrent.futures.ThreadPoolExecutor() as executor:
        future_to_query = {
            executor.submit(fetch_reddit_thread, query, post_limit, comment_limit, reply_limit, delay): query
            for query in queries
        }
        
        for future in concurrent.futures.as_completed(future_to_query):
            query = future_to_query[future]
            try:
                threads = future.result()
                all_threads.extend(threads)
            except Exception as exc:
                print(f"[ERROR] Reddit thread fetching for '{query}' failed: {exc}")

    return all_threads