"""Kiem tra ket noi Groq API va model duoi 10B parameter."""

import os
import sys

from dotenv import load_dotenv
from groq import Groq

sys.stdout.reconfigure(encoding="utf-8")

load_dotenv()

MODEL_NAME = "llama-3.1-8b-instant"  # 8B parameters, duoi nguong 10B


def main() -> None:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise SystemExit("Thieu GROQ_API_KEY trong file .env")

    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": "Tra loi ngan gon: 1+1 bang may?"}],
    )

    print(f"Model: {MODEL_NAME}")
    print("Response:", response.choices[0].message.content)


if __name__ == "__main__":
    main()
