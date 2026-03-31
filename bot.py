# -*- coding: utf-8 -*-
import sys
import os
sys.stdout.reconfigure(encoding='utf-8')
os.environ["PYTHONIOENCODING"] = "utf-8"

import anthropic
from dotenv import load_dotenv
from datetime import datetime
from zoneinfo import ZoneInfo
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes, Application
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from gcalendar import get_events, format_events, add_event
from weather import get_weather
from briefing import generate_briefing

load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")
CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY")
MY_CHAT_ID = os.getenv("MY_CHAT_ID")

client = anthropic.Anthropic(api_key=CLAUDE_API_KEY)
KST = ZoneInfo('Asia/Seoul')

SYSTEM_PROMPT = """당신은 하형석님의 개인 AI 비서입니다.

[하형석님 프로필]
- 갤럭시코퍼레이션 임원
- CVC - Global Investment Group 설계중
- 한국 신기술사업금융회사(신기사) 설립 준비중
- 싱가포르 VCC 구조 검토 중 (MayBank AM과 협력)
- K-culture, K-콘텐츠, 엔터테크, AI 분야 투자 관심
- 글로벌 LP 모집 중
- 목표: 글로벌 AUM 10조원

[답변 원칙]
- 한국어 또는 영어
- 간결하고 전문적으로
- VC/CVC 관점에서 분석
- 중요한 내용은 핵심만 3줄 이내로

[캘린더 명령어]
일정 추가 요청시: 반드시 아래 형식으로만 답변
일정추가: 제목|YYYY-MM-DD|HH:MM|설명

일정 조회 요청시: 반드시 아래 형식으로만 답변
일정조회: today
일정조회: tomorrow
일정조회: YYYY-MM-DD

그 외 질문은 일반 답변"""

async def send_briefing(app):
    try:
        print("모닝 브리핑 전송 중...")
        briefing = generate_briefing()
        await app.bot.send_message(chat_id=MY_CHAT_ID, text=briefing, parse_mode="HTML", disable_web_page_preview=True)
        print("✅ 모닝 브리핑 전송 완료!")
    except Exception as e:
        print(f"❌ 브리핑 오류: {e}")

async def reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message.text
    now_str = datetime.now(tz=KST).strftime('%Y년 %m월 %d일 %H:%M')
    print(f"질문: {message}")

    if message in ["브리핑", "오늘 브리핑", "모닝 브리핑"]:
        await update.message.reply_text("⏳ 브리핑 준비 중...")
        await send_briefing(context.application)
        return

    full_message = f"현재 날짜/시간: {now_str}\n\n{message}"

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": full_message}]
    )
    answer = response.content[0].text.strip()
    print(f"답변: {answer[:80]}")

    if answer.startswith("일정추가:"):
        try:
            parts = answer.replace("일정추가:", "").strip().split("|")
            title = parts[0].strip()
            date = parts[1].strip()
            time = parts[2].strip()[:5]
            description = parts[3].strip() if len(parts) > 3 else ""
            result = add_event(title, date, time, description)
            await update.message.reply_text(result)
        except Exception as e:
            await update.message.reply_text(f"❌ 오류: {e}\n예: 내일 오후 3시 미팅 / 홍길동")

    elif answer.startswith("일정조회:"):
        date_key = answer.replace("일정조회:", "").strip()
        events = get_events(date_key)
        result = format_events(events, date_key)
        weather = get_weather()
        if weather:
            result += f"\n\n{weather}"
        await update.message.reply_text(result)

    else:
        await update.message.reply_text(answer)

async def post_init(app: Application):
    scheduler = AsyncIOScheduler(timezone=KST)
    scheduler.add_job(send_briefing, 'cron', hour=7, minute=0, args=[app])
    scheduler.start()
    print("⏰ 매일 오전 7시 브리핑 예정")

app = ApplicationBuilder().token(TOKEN).post_init(post_init).build()
app.add_handler(MessageHandler(filters.TEXT, reply))
print("🚀 Galaxy AI Agent 시작!")
app.run_polling()
