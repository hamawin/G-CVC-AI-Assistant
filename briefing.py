# -*- coding: utf-8 -*-
import os
import re
import requests
import anthropic
from dotenv import load_dotenv
from datetime import datetime
from zoneinfo import ZoneInfo
from gcalendar import get_events, format_events
from weather import get_weather
from news import get_news

load_dotenv()
client = anthropic.Anthropic(api_key=os.getenv("CLAUDE_API_KEY"))
KST = ZoneInfo('Asia/Seoul')

SYSTEM_PROMPT = """You are a personal AI assistant for Hyung-Seok Ha.
He is an executive at Galaxy Corporation, preparing to establish a CVC (Corporate Venture Capital) and Global Investment Group.
Always respond in English."""

def shorten(url):
    try:
        r = requests.get(f"https://tinyurl.com/api-create.php?url={url}", timeout=5)
        return r.text if r.status_code == 200 else url
    except:
        return url

def generate_briefing():
    now = datetime.now(tz=KST)
    today_str = now.strftime('%Y년 %m월 %d일 (%A)')

    events = get_events("today")
    calendar_text = format_events(events, "today")
    weather_text = get_weather()

    articles = get_news()

    # 뉴스 텍스트 (번호 + 링크 포함)
    news_text = ""
    for i, a in enumerate(articles[:15], 1):
        news_text += f"[{i}] {a['title']}\n   {a['summary'][:500]}\n   LINK:{a['link']}\n\n"

    prompt = f"""Today is {today_str}.

[Today's Schedule]
{calendar_text}

[Weather]
{weather_text}

[Today's News]
{news_text}

Please write a morning briefing in the following format:

🌅 {today_str} Morning Briefing

📅 Today's Schedule
(Rules:
- Format: "HH:MM Title / Description"
- Example: 12:00 Lunch / with Jason
- Do NOT add any AI-generated comments
- Use original content only)

{weather_text}

📰 Top 3 Key News
(Rules:
- Select 3 most relevant news for Hyung-Seok Ha
- Start news immediately after header, no blank line
- Format for each news:
  [Title]
  2-line summary
  LINK:exact LINK value from news list
- One blank line between news items)

💡 Quote of the Day
(1 quote only, related to investment/business/leadership, include source, English or Korean, no translation)"""

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}]
    )

    briefing = response.content[0].text

    # LINK: 추출 후 단축 URL로 교체
    links = re.findall(r'LINK:(https?://\S+)', briefing)
    clean_briefing = re.sub(r'LINK:https?://\S+', '', briefing).strip()

    # 링크 섹션 추가
    if links:
        links_section = "\n\n🔗 뉴스 링크\n"
        for i, link in enumerate(links[:3], 1):
            short_link = shorten(link.strip())
            links_section += f"{short_link}\n"
        clean_briefing += links_section

    return clean_briefing
