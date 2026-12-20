import csv
from pathlib import Path
import argparse
from datetime import datetime
import json
import re

def one_line_inspect(line):
    is_null = 0
    problems = 0
    key = ''

    problem_type = []
    for i, item in enumerate(line):
        key += item
        if i == 0 and item == '':
            problems += 1
            is_null += 1
            problem_type.append('缺失') 
        elif i == 1 and item == '':
            problems += 1
            is_null += 1
            problem_type.append('缺失') 
        elif i == 3 and item == '':
            problems += 1
            is_null += 1
            problem_type.append('缺失') 
        elif i == 3 and item == '':
            problems += 1
            is_null += 1
            problem_type.append('缺失') 
        elif i == 4:
            if item == '':
                problems += 1
                is_null += 1
                problem_type.append('缺失')
            else:
                try:
                    num = float(item.strip())
                    if num < 0:
                        problems += 1
                        problem_type.append('金额非法-负数-疑似冲销')
                except ValueError:
                    problems += 1
                    if re.match(r'.,.', item.strip()):
                        problem_type.append('金额非法-存在千分位')
                    elif re.match(r'\D', item.strip()):
                        problem_type.append('金额非法-非数字')
                    elif re.match(r'\d.', item.strip()):
                        problem_type.append('金额非法-带单位')
        elif i == 5 :
            if item == '':
                problems += 1
                is_null += 1
                problem_type.append('缺失')
            else:
                try:
                    datetime.strptime(item, '%Y-%m-%d')
                except ValueError:
                    problems += 1
                    problem_type.append('日期非法')

    if is_null == 5:
        problems = 1
        problem_type = ['空行']

    return problems, problem_type, key


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', default=Path(__file__).parent/'corpus/expenses_dirty.csv')
    parser.add_argument('--target', default=Path(__file__).parent/'result/s2_t01_result.json')
    args = parser.parse_args()
    source = args.source
    target = args.target


    fail_lines = 0
    problems = 0
    try:
        with open(source, 'r') as f:
            data = csv.reader(f)
            # print(list(data))
            pure = list(data)[1:]
    except FileNotFoundError as e:
        print(f"文件{source}不存在")
        return 1
    except UnicodeDecodeError as e:
        print(f"文件{source}编码为非utf-8")
        return 2
    line_dict = {}
    problem_dict = {}
    result = {}
    for i, line in enumerate(pure):
        key = ''
        line_problems, problem_type, key = one_line_inspect(line)
        problems += line_problems
        if line_problems > 0:
            fail_lines += 1
        if line_dict.get(key, 0):
            problems += 1
            problem_type.append('重复')
            problem_dict[int(line_dict[key])].append('重复')
            fail_lines += 2
        else:
            line_dict[key] = str(i+2)
        problem_dict[i+2] = problem_type

    result['total'] = len(pure)
    result['fail_lines'] = fail_lines
    result['problems'] =problems
    result['lines'] = problem_dict

    
    print(result)
    with open(target, 'w') as f:
        f.write(json.dumps(result,ensure_ascii=False))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())