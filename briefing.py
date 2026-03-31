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

SYSTEM_PROMPT = """당신은 하형석님의 개인 AI 비서입니다.
갤럭시코퍼레이션 임원이며 CVC 설립 준비 중입니다."""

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

    prompt = f"""오늘은 {today_str}입니다.

[오늘 일정 원본]
{calendar_text}

[날씨]
{weather_text}

[오늘의 뉴스]
{news_text}

모닝 브리핑을 아래 형식으로 작성해주세요.

🌅 {today_str} 모닝 브리핑

📅 오늘의 일정
(규칙:
- "시간 제목 / 설명" 형식으로만 작성
- 예: 12:00 점심약속 / 범준 부장님
- AI가 임의로 추가한 말 절대 금지
- 원본 내용 그대로만 사용)

{weather_text}

📰 오늘의 핵심 뉴스 TOP3
(규칙:
- 하형석님에게 가장 관련 있는 3개 선택
- 빈줄 없이 바로 뉴스 시작
- 각 뉴스 형식:
  [제목]
  요약 2줄
  LINK:해당뉴스의LINK값 ← 반드시 원본 LINK: 값 그대로 복사
- 뉴스 사이 빈줄 하나)

💡 오늘의 명언
(투자, 비즈니스, 리더십 관련 명언 1개만, 출처 포함, 영어 또는 한국어 중 하나로만 출력, 번역 없이 하나만)"""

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
