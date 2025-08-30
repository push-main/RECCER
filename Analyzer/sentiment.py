from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()

# Input: list of comment texts
# Output: list of (text, sentiment_score)
def analyze_sentiment(comments):
    analyzed = []
    for comment in comments:
        sentiment = analyzer.polarity_scores(comment)["compound"]
        analyzed.append((comment, sentiment))
    return analyzed
