# -*- coding: utf-8 -*-
import os
import requests
from dotenv import load_dotenv

load_dotenv()
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
WEATHER_CITY = os.getenv("WEATHER_CITY", "Seoul")

def get_weather():
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={WEATHER_CITY}&appid={WEATHER_API_KEY}&units=metric&lang=kr"
        r = requests.get(url).json()
        temp = round(r['main']['temp'])
        feels = round(r['main']['feels_like'])
        desc = r['weather'][0]['description']
        humidity = r['main']['humidity']
        return f"🌤 서울 날씨: {desc} {temp}°C (체감 {feels}°C) 습도 {humidity}%"
    except:
        return ""
