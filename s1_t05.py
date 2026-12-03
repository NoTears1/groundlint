import sys
import os
from dotenv import load_dotenv
from pathlib import Path
from openai import OpenAI
import openai
import argparse

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--target', default=Path(__file__).parent/'result/s1_t05_result.txt')
    args = parser.parse_args()
    target = args.target

    load_dotenv()
    key = os.getenv('SILICON_API_KEY')
    url = os.getenv('SILICON_BASE_URL')
    model = os.getenv('SILICON_MODEL')

    messages = [
        {"role":"user", "content":input('user:')}
    ]

    session_log = '== 对话记录 ==\n'
    client = OpenAI(api_key=key, base_url=url)

    while messages[-1]["content"] != 'exit':
        try:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                stream=True
            )
            print(f'{model}:')
            whole_content = ''
            for chunk in response:
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta
                content = getattr(delta, 'content', None)
                if content:
                    print(content, end="", flush=True)
                whole_content += content
            print('\n')
            messages.append({"role":"assistant","content":whole_content})
            messages.append({"role":"user","content":input("user:")})
        except openai.APIStatusError as e:
            print(e)
            return 1
    
    for i, m in enumerate(messages):
        if i%2 == 0:
            session_log += f'第{i/2+1}轮：\n'
        session_log += f'\t{m['role']}:{m['content']}\n'

    round2 = f'\n== 上下文验证 ==\n第2轮的提问：{messages[2]['content']}\n模型的答复：{messages[3]['content']}\n'
    how_exit = f'\n== 退出验证 ==\n怎么退出的：输入{messages[-1]['content']}\n退出前的对话轮数：{int(len(messages)/2)}\n'

    with open(target, 'w') as f:
        f.write(session_log+round2+how_exit)

    return 0

if __name__ == '__main__':
    raise SystemExit(main())