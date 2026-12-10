import os
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain.text_splitter import CharacterTextSplitter
import re
import requests
from openai import AsyncOpenAI
from dotenv import load_dotenv
import os


load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

async def answer(system,
                 user_query,
                 model='gpt-4o-mini',
                 temp=0.7):
    client = AsyncOpenAI(
        api_key=api_key,
        base_url="https://api.proxyapi.ru/v1",
    )
    
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content":
         "Ответь на вопрос пользователя как знаток произведений Дж. Р. Р. Толкиена "
         "(«Хоббит», «Властелин колец», «Сильмариллион» и др.).\n"
         "Ответ должен быть в стихотворной форме (стихи с рифмой и ритмом).\n\n"
         f"Вопрос: {user_query}"}
    ]
    response = await client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temp)
    return response.choices[0].message.content
