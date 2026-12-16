import os
import sys
from openai import OpenAI
import openai
import argparse
from pathlib import Path
from dotenv import load_dotenv
import sqlite3
from datetime import datetime

# 打开历史对话和开新对话
# 一个messages类，getmessages、setmessages，messages类创建一个表存对话记录

class Message:
    def __init__(self):
        self.db = r'messages.db'

    def new_table(self, table_name):
        init_con = sqlite3.connect(self.db)
        cur = init_con.cursor()
        cur.execute(f"CREATE TABLE {table_name}(turn, role, content)")
        init_con.commit()
        init_con.close()


    def get_messages(self, table_name):
        con = sqlite3.connect(self.db)
        cur = con.cursor()
        res = cur.execute(f"SELECT role, content FROM {table_name} ORDER BY turn asc")
        messages_list = res.fetchall()
        con.close()
        messages = []
        if messages_list:
            for m in messages_list:
                messages.append({"role": m[0], "content": m[1]})
            
        return messages

    def set_messages(self, table_name, messages):
        con = sqlite3.connect(self.db)
        cur = con.cursor()
        res = cur.execute(f'SELECT max(turn) FROM {table_name}')
        turn_list = res.fetchone()
        if turn_list[0]:
            print(turn_list)
            turn = int(turn_list[0])
        else:
            turn = 0
        values = []
        insert_sql = f'INSERT INTO {table_name} VALUES (?,?,?)'

        print(messages[turn:])
        for m in messages[turn:]:
            turn += 1
            values.append((turn, m['role'], m['content']))
        if len(values) > 0:
            cur.executemany(insert_sql, values)
            con.commit()
        con.close()

    def get_tables(self):
        con = sqlite3.connect(self.db)
        cur = con.cursor()
        res = cur.execute("SELECT name FROM sqlite_master WHERE TYPE = 'table' AND name NOT LIKE 'sqlite%';")
        tables_list = res.fetchall()
        tables = [t[0] for t in tables_list]

        return tables

        



def main():
    load_dotenv()
    url = os.getenv('SILICON_BASE_URL')
    model = os.getenv('SILICON_MODEL')
    key = os.getenv('SILICON_API_KEY')

    parser = argparse.ArgumentParser()
    parser.add_argument('--target', default=Path(__file__).parent/'result/s1_t08_result.txt')
    args = parser.parse_args()
    target = args.target

    msg = Message()
    tables = msg.get_tables()
    opt = input('是否开启新对话（y/n）：')
    if opt == 'y':
        table_name = f'session_{str(datetime.now().strftime("%Y_%m_%d_%h_%M"))}'
        print(table_name)
        msg.new_table(table_name)
    else:
        if tables:
            for t in tables:
                print(t)
            table_name = input('请选择历史对话：')
        else:
            table_name =  f'session_{str(datetime.now().strftime("%Y_%m_%d"))}'
            msg.new_table(table_name)
            print('无历史对话，将开启新对话')

    messages = msg.get_messages(table_name)
    if len(messages) > 0:
        for m in messages:
            print(f'{m['role']}:{m['content']}')
        messages.append({"role": "user", "content": input("user: ")})
    else:
        messages.append({"role": "user", "content": input("user: ")})

    client = OpenAI(api_key=key, base_url=url)
    
    while messages[-1]['content'] != 'exit':
        try:
            response = client.chat.completions.create(messages=messages, model=model, stream=True)
            print(f'{model}：')
            whole_content = ''
            for chunk in response:
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta
                content = getattr(delta, 'content', None)
                # if chunk.usage:
                    # print(chunk.usage)
                if content:
                    print(content, end="", flush=True)
                whole_content += content
            print('\n')
            messages.append({"role":"assistant", "content": whole_content})
            messages.append({"role":"user","content":input("user:")})
        except openai.APIStatusError as e:
            print(e)
            msg.set_messages(table_name, messages)
            return 1

    msg.set_messages(table_name, messages[:-1])

    return 0

if __name__ == "__main__":
    raise SystemExit(main())





