from openai import OpenAI
import openai
from pathlib import Path
import argparse
import sys
import os
from dotenv import load_dotenv

def main():
    load_dotenv(override=True)
    model = os.getenv('SILICON_MODEL')
    key = os.getenv('SILICON_API_KEY')
    url = os.getenv('SILICON_BASE_URL')
    messages = [
        {"role":"user","content":"who are you"}
    ]

    parser = argparse.ArgumentParser()
    parser.add_argument('--target', default='/home/wmy/projects/groundlint/result/s1_t04_result.txt')
    args = parser.parse_args()
    target = Path(args.target)
    with open(target, 'w') as f:
        f.write("== 流式逐块输出 ==\n")
    try:
        client = OpenAI(api_key=key, base_url=url)
        response = client.chat.completions.create(
            model = model,
            messages=messages,
            stream=True
        )

        for chunk in response:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            reasoning_content = getattr(delta, 'reasoning_content', None)
            content = getattr(delta, 'content', None)
            with open(target, 'a') as f:
                if reasoning_content:
                    print(f"{reasoning_content}", end="", file=f, flush=True)
                if content:
                    print(content, end="", file=f, flush=True)
            finish_reason = chunk.choices[0].finish_reason
                
        print(response)
        result = f'\n\n== 结束事件 ==\n观察到的结束标志：只打印了思考过程和content，没观察到\n最后一块的finish_reason：{finish_reason}\n\n== 与非流式的差别 ==\n同样的请求，非流式需要等到全部发送完才能输出，而流式则收到就会输出，如何判断收完不知道，非流式直接一次输出所有结果，流式输出内容不变了应该就收完了\n'

        with open(target, 'a') as f:
            f.write(result)

    except openai.APIStatusError as e:
        print(f"{e.response.status_code}:{e.response.text}")
        sys.exit(1)
if __name__ == "__main__":
    raise SystemExit(main())