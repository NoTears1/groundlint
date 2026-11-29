import json
import sys
from pathlib import Path
import argparse

def execute(source):
    content = json.loads(source)
    # print(content)

    docs = len(content['documents'])
    asts = 0
    sts_yj = 0
    sts_md = 0
    sts_wfg = 0
    sts_rg = 0
    prbs = 0
    prb_list = []

    for key, value in content.items():
        if key != 'documents' and isinstance(value, list):
            prbs += 1
            prb_list.append({'loc':key,'prb':'悬空对象', 'deal':'放进documents'})
    
    for doc in content['documents']:
        if len(doc['assertions']) > 0:
            asts += len(doc['assertions'])
            for ast in doc['assertions']:
                try:
                    if ast['status'] == '有据':
                        sts_yj += 1
                    elif ast['status'] == '矛盾':
                        sts_md += 1
                    elif ast['status'] == '未覆盖':
                        sts_wfg += 1
                    elif ast['status'] == '需人工判定':
                        sts_rg += 1
                    else:
                        prbs += 1
                        prb_list.append({'loc':ast['id'], 'prb':'status值不合法', 'deal':'替换为合法值：'})
                except KeyError:
                    prbs += 1
                    prb_list.append({'loc':ast['id'], 'prb':'缺少status字段', 'deal':'添加字段'})
        else:
            prbs += 1
            prb_list.append({'loc':doc['file'], 'prb':'断言为空', 'deal':'添加断言'})

    return docs, asts, sts_yj, sts_md, sts_wfg, sts_rg, prbs, prb_list
def display(docs, asts, sts_yj, sts_md, sts_wfg, sts_rg, prbs, prb_list):
    summary = f'== 核查结果摘要 ==\n文档数：\t\t{docs}\n断言总数：\t\t{asts}\n按状态统计：\n\t有据：\t{sts_yj}\n\t矛盾：\t{sts_md}\n\t未覆盖：\t{sts_wfg}\n\t需人工判定：\t{sts_rg}\n数据问题：\t\t{prbs}\n'
    detail = '== 数据问题明细 ==\n'
    for i in prb_list:
        detail += f'{i['loc']}\t{i['prb']}\t{i['deal']}\n'
    result = summary+detail
    print(result) 
    return result
def main():

    parser = argparse.ArgumentParser()
    parser.add_argument('--source', dest='source', default='/home/wmy/projects/groundlint/corpus/check_results.json')
    parser.add_argument('--target', dest='target', default='/home/wmy/projects/groundlint/s1_t02_result.txt')
    args = parser.parse_args()

    source = Path(args.source)
    target = Path(args.target)
    docs, asts, sts_yj, sts_md, sts_wfg, sts_rg, prbs, prb_list = execute(source.read_text())
    result = display(docs, asts, sts_yj, sts_md, sts_wfg, sts_rg, prbs, prb_list)

    with open(target, 'w') as f:
        f.write(result)

    assert docs == 2
    assert asts == 5
    assert sts_yj == 1
    assert sts_md == 1
    assert sts_wfg == 1
    assert sts_rg == 0
    assert prbs == 4

    
if __name__ == '__main__':
    main()