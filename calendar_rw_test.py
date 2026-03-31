# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
import os
import pickle
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from datetime import datetime, timedelta

SCOPES = ['https://www.googleapis.com/auth/calendar']

def get_service():
    creds = None
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as f:
            creds = pickle.load(f)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.pickle', 'wb') as f:
            pickle.dump(creds, f)
    return build('calendar', 'v3', credentials=creds)

def add_event(title, date_str, time_str):
    service = get_service()
    dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
    end_dt = dt + timedelta(hours=1)
    event = {
        'summary': title,
        'start': {'dateTime': dt.isoformat(), 'timeZone': 'Asia/Seoul'},
        'end': {'dateTime': end_dt.isoformat(), 'timeZone': 'Asia/Seoul'},
    }
    result = service.events().insert(calendarId='primary', body=event).execute()
    print(f"✅ 일정 추가 완료: {result['summary']}")
    print(f"   날짜: {dt.strftime('%Y년 %m월 %d일 %H:%M')}")
    print(f"   링크: {result.get('htmlLink')}")

def get_today_events():
    service = get_service()
    now = datetime.utcnow()
    start = now.replace(hour=0, minute=0, second=0).isoformat() + 'Z'
    end = now.replace(hour=23, minute=59, second=59).isoformat() + 'Z'
    events = service.events().list(
        calendarId='primary',
        timeMin=start,
        timeMax=end,
        singleEvents=True,
        orderBy='startTime'
    ).execute().get('items', [])
    print(f"\n📅 오늘 일정 {len(events)}개:")
    for e in events:
        t = e['start'].get('dateTime', e['start'].get('date'))
        print(f"  - {t}: {e['summary']}")

if __name__ == '__main__':
    print("=== 일정 추가 테스트 ===")
    add_event("테스트 미팅", "2026-04-01", "14:00")
    print("\n=== 오늘 일정 조회 ===")
    get_today_events()
