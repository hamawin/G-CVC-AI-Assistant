# -*- coding: utf-8 -*-
import os
import pickle
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/calendar']
KST = ZoneInfo('Asia/Seoul')

def get_calendar_service():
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

def add_event(title, date_str, time_str, description=""):
    try:
        service = get_calendar_service()
        dt = datetime.strptime(f"{date_str.strip()} {time_str.strip()[:5]}", "%Y-%m-%d %H:%M").replace(tzinfo=KST)
        end_dt = dt + timedelta(hours=1)
        event = {
            'summary': title.strip(),
            'start': {'dateTime': dt.isoformat(), 'timeZone': 'Asia/Seoul'},
            'end': {'dateTime': end_dt.isoformat(), 'timeZone': 'Asia/Seoul'},
        }
        if description.strip():
            event['description'] = description.strip()
        service.events().insert(calendarId='primary', body=event).execute()
        result = f"✅ 일정 추가 완료!\n📅 {dt.strftime('%Y년 %m월 %d일 %H:%M')}\n📌 {title.strip()}"
        if description.strip():
            result += f"\n📝 {description.strip()}"
        return result
    except Exception as e:
        return f"❌ 일정 추가 실패: {e}"

def get_events(date_str):
    try:
        service = get_calendar_service()
        if date_str == "today":
            target = datetime.now(tz=KST)
        elif date_str == "tomorrow":
            target = datetime.now(tz=KST) + timedelta(days=1)
        else:
            target = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=KST)

        start = target.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
        end = target.replace(hour=23, minute=59, second=59, microsecond=0).isoformat()

        all_events = []
        calendars = service.calendarList().list().execute().get('items', [])
        for cal in calendars:
            try:
                evs = service.events().list(
                    calendarId=cal['id'],
                    timeMin=start,
                    timeMax=end,
                    singleEvents=True,
                    orderBy='startTime'
                ).execute().get('items', [])
                all_events.extend(evs)
            except:
                pass

        return sorted(all_events, key=lambda x: x['start'].get('dateTime', x['start'].get('date')))
    except Exception as e:
        return []

def format_events(events, date_str):
    if date_str == "today":
        target = datetime.now(tz=KST)
    elif date_str == "tomorrow":
        target = datetime.now(tz=KST) + timedelta(days=1)
    else:
        target = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=KST)

    date_label = target.strftime('%m월 %d일')

    if not events:
        return f"📅 {date_label} 일정이 없습니다."

    result = f"📅 {date_label} 일정 {len(events)}개:\n\n"
    for e in events:
        t = e['start'].get('dateTime', e['start'].get('date'))
        if 'T' in t:
            t = datetime.fromisoformat(t).strftime('%H:%M')
        title = e.get('summary', '제목없음')
        location = e.get('location', '')
        description = e.get('description', '')
        result += f"• {t} {title}\n"
        if location:
            result += f"  📍 {location}\n"
        if description:
            result += f"  📝 {description[:100]}\n"
        result += "\n"
    return result.strip()
