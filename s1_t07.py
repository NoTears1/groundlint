import os
import sys
from pathlib import Path
from openai import OpenAI
import openai
import argparse
from dotenv import load_dotenv
import json

def main():

    parser = argparse.ArgumentParser()
    parser.add_argument('--corpus', default=Path(__file__).parent/'corpus/corpus_sample.txt')
    parser.add_argument('--prompt', default=Path(__file__).parent/'prompts/extract_assertions.txt')
    parser.add_argument('--target', default=Path(__file__).parent/'result/s1_t07_result.txt')
    parser.add_argument('--json', default=Path(__file__).parent/'result/s1_t07_json.json')
    args = parser.parse_args()
    corpus = args.corpus
    prompt = args.prompt
    target = args.target
    json_path = args.json

    load_dotenv()
    url = os.getenv('SILICON_BASE_URL')
    model = os.getenv('SILICON_MODEL')
    key = os.getenv('SILICON_API_KEY')

    context = '以下是一段语料：\n'
    corpus_list = Path(corpus).read_text().splitlines()
    for line in corpus_list[:30]:
        context += line + '\n'

    context += '\n以下是输出要求和范例：\n'
    context += Path(prompt).read_text() + '\n'
    is_evidence = input('是否有证据（y/n）：')
    keyword = input('请输入文物名：')
    context += f'\n在上面的语料中查找{keyword}的信息并按要求输出。'

    messages = [
        {"role":"user", "content":context}
    ]
    result = ''
    if is_evidence == 'y':
        result += '== 有证据那次 ==\n'
    else:
        result += '== 无证据那次 ==\n'
    client = OpenAI(base_url=url, api_key=key)
    try:
        whole_content = ''
        response = client.chat.completions.create(model=model, messages=messages, stream=True)
        for chunk in response:
            if not chunk.choices:
                continue
            delta =chunk.choices[0].delta
            content = getattr(delta, 'content', None)
            if content:
                whole_content += content
        try:
            content_json = json.loads(whole_content)
            Path(json_path).write_text(whole_content)
        except json.JSONDecodeError as e:
            print("json解析错误")
        result += f'输入：{keyword}\n输出原文：{whole_content}'
        with open(target, 'a') as f:
            f.write(result)
    

    except openai.APIStatusError as e:
        print(e)
        return 1


    return 0

if __name__ == '__main__':
    raise SystemExit(main())

        

