from dotenv import load_dotenv
from openai import OpenAI
import openai
import os
import argparse
import sys

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--target', default='/home/wmy/projects/groundlint/s1_t03_result.txt')
    args = parser.parse_args()
    target = args.target

    load_dotenv(override=True)
    key = os.getenv('SILICON_API_KEY')
    url = os.getenv('SILICON_BASE_URL')
    model = os.getenv('SILICON_MODEL')
    messages = [
                {"role":"user","content":"who are you"}
            ]

    print(model)
    result = ''
    try:
        client = OpenAI(api_key=key, base_url=url)
        response = client.chat.completions.create(
            model=model,
            messages=messages        )
        print(dict(response))
        
        request_result = f'== 请求字段对应 ==\n字段\t取值\t来源\nmodel\t{model}\tSILICON_MODEL\nbase url\t{url}\tSILICON_BASE_URL\nmessages\t{messages}\t用户提问\n\n'
        response_result = f'== 响应字段对应 ==\n字段\t实际返回值\nchoices[0].message.content\t{response.choices[0].message.content}\nusage.prompt_tokens\t{response.usage.prompt_tokens}\nusage.completion_tokens\t{response.usage.completion_tokens}\nusage.total_tokens\t{response.usage.total_tokens}\nfinish_reason\t{response.choices[0].finish_reason}\n\n'

        result = request_result + response_result+str(response)
        print(result)
        with open(target, 'w') as f:
            f.write(result)

    except openai.APIStatusError as e:
        print(e.response.text)
    except openai.OpenAIError as e:
        print(e)
        no_key_result = f'== 无密钥分支 ==\n怎么让脚本都不到密钥：\t不要取密钥的环境变量\n看到的报错原文\t{e}\n退出码：1'
        result = no_key_result
        print(result)

        with open(target, 'w') as f:
            f.write(result)
        sys.exit(1)

if __name__ == '__main__':
    raise SystemExit(main())
