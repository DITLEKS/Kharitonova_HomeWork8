from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, Field, validator
from datetime import date
import re
import json
from pathlib import Path

app = FastAPI()
DATA_PATH = Path("abonents.json")

CYRILLIC_RE = re.compile("^[А-ЯЁ][а-яё]+$")

class AbonRequest(BaseModel):
    фамилия: str = Field(..., description="Фамилия с заглавной буквы, только кириллица")
    имя: str = Field(..., description="Имя с заглавной буквы, только кириллица")
    дата_рождения: date
    телефон: str = Field(..., max_length=20)
    email: EmailStr

    @validator("фамилия")
    def surname_cyrillic(cls, value):
        if not CYRILLIC_RE.match(value):
            raise ValueError("Фамилия должна быть на кириллице и с заглавной буквы")
        return value

    @validator("имя")
    def name_cyrillic(cls, value):
        if not CYRILLIC_RE.match(value):
            raise ValueError("Имя должно быть на кириллице и с заглавной буквы")
        return value

    @validator("телефон")
    def phone_valid(cls, value):
        digits = re.sub(r'\D', '', value)
        if len(digits) < 10:
            raise ValueError("Телефон должен содержать не менее 10 цифр")
        return value

@app.post("/abonent/")
def create_abonent(data: AbonRequest):
    obj = data.dict()
    # Сохраняем данные в JSON-файл (дописываем в список)
    existed = []
    if DATA_PATH.exists():
        with DATA_PATH.open("r", encoding="utf-8") as f:
            existed = json.load(f)
    existed.append(obj)
    with DATA_PATH.open("w", encoding="utf-8") as f:
        json.dump(existed, f, ensure_ascii=False, indent=2)
    return {"status": "ok", "abonent": obj}