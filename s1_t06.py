import sys
from pathlib import Path
import argparse
import json

def mock_request(source, test_case, request_num):
    data = json.loads(Path(source).read_text())
    # print(data)
    if test_case in ['1', '2']:
        kind = data["cases"][int(test_case)-1]['attempts'][request_num]['kind']
        status = data['cases'][int(test_case)-1]['attempts'][request_num]['http_status']
        body = data['cases'][int(test_case)-1]['attempts'][request_num]['body']
        # print(kind)
        return kind, status, body
    elif test_case == '3':
        kind = data['cases'][int(test_case)-1]['attempts'][request_num]['kind']
        status = data['cases'][int(test_case)-1]['attempts'][request_num]['error_type']
        body = data['cases'][int(test_case)-1]['attempts'][request_num]['detail']

        return kind, status, body
    elif test_case == '4':
        kind = data['cases'][int(test_case)-1]['attempts'][request_num]['kind']
        status = '200'
        body = data['cases'][int(test_case)-1]['attempts'][request_num]['body']

        return kind, status, body



    

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', default=Path(__file__).parent/'corpus/mock_failures.json')
    parser.add_argument('--target', default=Path(__file__).parent/'result/s1_t06.txt')
    args = parser.parse_args()
    source = args.source
    target = args.target

    request_num = 0

    while True:
        test_case = input('请输入测试类型（1、2、3、4，exit退出）：')
        if test_case == 'exit':
            return 0
        else:
            kind, status, body = mock_request(source, test_case, request_num)
            # assert status == '401'
            if status == 401:
                print(f'{body}\n请检查API配置。\n')
            elif status == 429:
                while request_num < 2:
                    request_num += 1
                    kind, status, body = mock_request(source, test_case, request_num)     
                    print(f'{status}:网络问题，重试次数:{request_num}\n')
                    if status == '200':
                        break
                print(f'{status}:{body}')
                request_num = 0
            elif status == 'APITimeoutError':
                while request_num < 2:
                    request_num += 1
                    print(f'{status}:网络问题，重试次数:{request_num}\n')
                    kind, status, body = mock_request(source, test_case, request_num)
                    if status == '200':
                        break
                print(f'{status}:{body}')
                request_num = 0
            elif status == '200':
                try:
                    text = json.loads(body)
                except json.decoder.JSONDecodeError as e:
                    print('返回消息解析失败。')
            


    
if __name__ == "__main__":
    raise SystemExit(main())
    


