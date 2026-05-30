CREDIBLE_SOURCES = {
    "reuters.com": 95, "apnews.com": 95, "bbc.com": 90, "npr.org": 90,
    "cnn.com": 80, "nytimes.com": 85, "washingtonpost.com": 85,
    "theguardian.com": 85, "wsj.com": 90, "abcnews.go.com": 80,
    "cbsnews.com": 80, "nbcnews.com": 80, "usatoday.com": 75,
    "time.com": 80, "newsweek.com": 75, "economist.com": 90,
}

UNRELIABLE_SOURCES = {
    "infowars.com": 5, "naturalnews.com": 10, "beforeitsnews.com": 15,
    "worldnewsdailyreport.com": 5, "theonion.com": 0, "clickhole.com": 0,
    "satirewire.com": 0, "fakenewswebsite.com": 5,
}


class PrimitiveRef:
    def __init__(self, current=None):
        self.current = current
