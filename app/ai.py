from email import message
import os
from dotenv import load_dotenv
from openai import OpenAI
from google import genai
from pydantic import BaseModel
from enum import Enum
from typing import List, Optional, Dict
from datetime import date, datetime

class Sentiment(str, Enum):
    VERY_POSITIVE = "very positive"
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    VERY_NEGATIVE = "very_negative"
    DISTRESSED = "distressed"


class Logs(BaseModel):
    symptom_log: str
    food: str
    mood: str

class Daily_Review(BaseModel):
    sentiment: Sentiment
    quick_summary: str


load_dotenv()

openai_api_key = os.getenv("OPENAI_API_KEY")
gemini_api_key = os.getenv("GEMINI_API_KEY")
hf_token = os.getenv("HF_TOKEN")

gemini = genai.Client()

def daily_summary(info):
    prompt_gemini = f"You are a usefull assistant who gets the health information about the user. You will need to turn all that information into meaningfull summary as a json schema provided. User provided information: '{info}'"

    response = gemini.models.generate_content(
        model="gemini-3-flash-preview",
        contents=prompt_gemini,
        config={
            "response_mime_type": "application/json",
            "response_json_schema": Daily_Review.model_json_schema(),
        },
    )

    response = Daily_Review.model_validate_json(response.text)
    return response


gpt = OpenAI(api_key=openai_api_key)

system_prompt = "You are a usefull assistant who gets the health information about the user, such as log symptoms, food, mood. You will need to give a very brief feedback to the user based on that information"

def health_summary(prompt):
    response = gpt.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "system", "content": system_prompt},
        {"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content




