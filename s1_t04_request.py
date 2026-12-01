from pathlib import Path
from openai import OpenAI
import requests
import json
from dotenv import load_dotenv
import os
import sys
import argparse
import traceback

def main():

    parser = argparse.ArgumentParser()
    parser.add_argument('--target', default=Path(__file__).parent/'result/s1_t04_request_result.txt')
    args = parser.parse_args()
    target = args.target

    load_dotenv()
    model = os.getenv('SILICON_MODEL')
    key = os.getenv('SILICON_API_KEY')
    url = os.getenv('SILICON_BASE_URL')
    messages = [
        {"role":"user","content":"who are you"}
    ]

    # 构建payload
    payload = {
        "model" : model,
        "messages" : messages,
        "stream" : True
    }

    # 构建headers
    headers = {
        "accept" : "application/json",
        "content-type" : "application/json",
        "authorization" : "Bearer "+key
    }
    try:
        response = requests.post(url=url+'/chat/completions', headers=headers, json=payload, stream=True)

        if response.status_code == 200:

            end_flag = '[DONE]'
            # print(response.text)
            with open(target, 'w') as f:
                f.write('== 流式逐块输出 ==')
            result = f'\n\n== 结束事件 ==\n观察到的结束标志：{end_flag}\n'
            finish_reason = ''
            for chunk in response.iter_lines():
                if chunk:
                    chunk_str = chunk.decode("utf-8").replace('data: ', '')
                    if chunk_str != end_flag:
                        chunk_data = json.loads(chunk_str)
                        delta = chunk_data['choices'][0].get('delta', {})
                        content = delta.get('content', '')
                        reasoning_content = delta.get('reasoning_content', '')
                        with open(target, 'a') as f:
                            if content:
                                print(content, file=f, flush=True, end='')
                            if reasoning_content:
                                print(content, file=f, flush=True, end='')
                        finish_reason = chunk_data['choices'][0].get('finish_reason', '')
            result += f'最后一块的finish_reason：{finish_reason}\n\n == 如何判断收完了 ==\n看finish_reason是不是stop'       
            
            with open(target, 'a') as f:
                f.write(result)
        else:
            print(f"{response.status_code}:{response.text}")
            return 1
    except InterruptedError as e:
        print(f"异常中断：{e}")
        return 1
    except KeyboardInterrupt as e:
        with open(target, 'a') as f:
            print(f"\n手动中断{traceback.format_exc()}", file=f)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())