# -*- coding: utf-8 -*-
import feedparser

feedparser.USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"

RSS_FEEDS = [
    "https://techcrunch.com/feed/",
    "https://globalventuring.com/feed/",
    "https://platum.kr/feed",
    "https://www.venturesquare.net/feed",
    "https://e27.co/feed/",
    "https://hnrss.org/frontpage",
]

KEYWORDS = [
    "CVC", "VC", "venture", "startup", "AI",
    "Singapore", "K-culture", "Kpop",
    "HYBE", "SM", "JYP", "YG",
    "Nvidia", "Tesla", "Meta", "Microsoft", "Robot",
    "fund", "LP", "investment",
    "신기사", "벤처", "투자", "펀드", "싱가포르", "한류"
]

def get_news():
    articles = []
    for url in RSS_FEEDS:
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:10]:
                title = str(entry.get("title", ""))
                summary = str(entry.get("summary", ""))
                link = str(entry.get("link", ""))
                matched = [k for k in KEYWORDS if k.lower() in (title + summary).lower()]
                if matched:
                    articles.append({
                        "title": title,
                        "summary": summary[:500],
                        "link": link,
                        "keywords": matched[:3]
                    })
        except:
            pass
    return articles
