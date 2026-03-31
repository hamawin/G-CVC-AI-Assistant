# -*- coding: utf-8 -*-
import os
import pickle
import base64
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/calendar']
KST = ZoneInfo('Asia/Seoul')

def get_calendar_service():
    creds = None

    # Railway 환경변수에서 토큰 읽기
    google_token = os.getenv("GOOGLE_TOKEN")
    if google_token:
        token_data = base64.b64decode(google_token)
        creds = pickle.loads(token_data)

    # 로컬 token.pickle 읽기
    elif os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as f:
            creds = pickle.load(f)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            # 갱신된 토큰 저장
            if os.path.exists('token.pickle'):
                with open('token.pickle', 'wb') as f:
                    pickle.dump(creds, f)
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
        result = f"✅ Event added!\n📅 {dt.strftime('%Y-%m-%d %H:%M')}\n📌 {title.strip()}"
        if description.strip():
            result += f"\n📝 {description.strip()}"
        return result
    except Exception as e:
        return f"❌ Failed to add event: {e}"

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

    date_label = target.strftime('%B %d')

    if not events:
        return f"📅 No events on {date_label}."

    result = f"📅 {date_label} — {len(events)} event(s):\n\n"
    for e in events:
        t = e['start'].get('dateTime', e['start'].get('date'))
        if 'T' in t:
            t = datetime.fromisoformat(t).strftime('%H:%M')
        title = e.get('summary', 'No title')
        location = e.get('location', '')
        description = e.get('description', '')
        result += f"• {t} {title}\n"
        if location:
            result += f"  📍 {location}\n"
        if description:
            result += f"  📝 {description[:100]}\n"
        result += "\n"
    return result.strip()
