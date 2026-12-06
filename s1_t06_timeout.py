import sys
import os
from pathlib import Path
from dotenv import load_dotenv
import argparse
from openai import OpenAI
import openai

def main():
    load_dotenv()
    url = os.getenv('SILICON_BASE_URL')
    model = os.getenv('SILICON_MODEL')
    key = os.getenv('SILICON_API_KEY')
    messages = [
        {"role":"user","content":"who are you"}
    ]
    parser = argparse.ArgumentParser()
    parser.add_argument('--target', default=Path(__file__).parent/'result/s1_t06_timeout.txt')
    args = parser.parse_args()
    target = args.target

    client = OpenAI(api_key=key, base_url=url)
    try:
        response = client.chat.completions.create(model=model, messages=messages, timeout=1)
    except openai.APITimeoutError as e:
        print(e)
        return 1


    return 0

if __name__ == '__main__':
    raise SystemExit(main())