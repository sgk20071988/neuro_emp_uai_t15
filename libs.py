import os
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain.text_splitter import CharacterTextSplitter
import re
import requests
from openai import AsyncOpenAI, APITimeoutError, APIConnectionError, APIError
from dotenv import load_dotenv
import logging


load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
os.environ["OPENAI_API_KEY"] = api_key

if not api_key:
    logging.critical("КРИТИЧЕСКАЯ ОШИБКА: Переменная OPENAI_API_KEY не найдена! "
                     "Проверьте файл .env или настройки docker-compose.yml.")
    raise ValueError("OPENAI_API_KEY is missing")

async def answer(system,
                 user_query,
                 history=None,  # <--- Добавили параметр
                 model='gpt-4o-mini',
                 temp=0.7):
    client = AsyncOpenAI(
        api_key=api_key,
        base_url="https://api.proxyapi.ru/v1",
        timeout=15.0,  
        max_retries=2  
    )
    
    # 1. Системный промпт (задает роль)
    messages = [{"role": "system", "content": system}]
    
    # 2. История диалога (если есть)
    if history:
        messages.extend(history)
        
    # 3. Текущий запрос
    messages.append({
        "role": "user", 
        "content": (
            "Ответь на вопрос пользователя как знаток произведений Дж. Р. Р. Толкиена "
            "(«Хоббит», «Властелин колец», «Сильмариллион» и др.).\n"
            "Ответ должен быть в стихотворной форме (стихи с рифмой и ритмом).\n"
            "СТРОГОЕ ОГРАНИЧЕНИЕ ПО ДЛИНЕ: не более 8-12 строк (одна строфа).\n\n"
            f"Вопрос: {user_query}"
        )
    })
    
    try:
        response = await client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temp,
        )
        return response.choices[0].message.content
        
    except APITimeoutError:
        logging.error("OpenAI API Timeout.")
        return "⏳ Прости, путник, магия Средиземья сегодня медлительна. Сервер не успел ответить вовремя."
    except APIConnectionError:
        logging.error("OpenAI API Connection Error.")
        return "🌐 Кажется, голубиная почта не долетает до Средиземья (ошибка сети)."
    except APIError as e:
        logging.error(f"OpenAI API Error: {e}")
        return "🛑 Ох, что-то пошло не так в палантире. Попробуйте позже."
    except Exception as e:
        logging.error(f"Неизвестная ошибка: {e}")
        return "❓ Неведомая сила помешала получить ответ."