## S1-T01

### 第一次实现
遇到的问题：
1. 完全没有思路，只能想到逐字符遍历
2. 对于如何按出现时间排序没想到简洁的实现，这个已放弃
3. 问了AI`sorted()`按字典值排序的用法
4. 总行数利用换行统计、总段数利用连续换行统计

### 第二次实现

本次语料只取前30行

#### 预期

1. 行数:30
2. 段数:1
3. 字数:2185
4. TOP3:肉眼无法估计

### 4个优化

关于段数的统计：看了AI的提示，自己写的时候还错了，我的思路还是去抓空行，而正确的思路是抓下一段；另外，在统计空行时开始忘了用`strip()`导致有一个空行没算上

关于退出码：程序里用`sys.exit(1)`，但命令行重定向要用`2>fail.txt`

topn：错误处理时，怎么判断会发生什么类型的error，（type error没发现，只处理了value error）

正确统计字数问了AI才知道用`isspace()`

### 为什么用现在的切词法

1. 不依赖第三方库
2. 结果稳定易复现
3. >2才算词自动过滤停用词

## S1-T02

### 问题自查
很久没练了，对argparse的用法又生疏了。

### 第一次实现预期
1. 文档总数：2
2. 断言总数：5
3. 状态统计：
    1. 有据：1
    2. 矛盾：1
    3. 未覆盖：1
    4. 需人工判定：0
4. 数据问题：4

## S1-T03

在开始的时候，发现没装`python-dotenv`，于是用`pip install python-dotenv`安装。
发现连`pip`都没装，于是先装`pip`，`sudo apt install python3-pip`
又报错：
```text
error: externally-managed-environment

× This environment is externally managed
╰─> To install Python packages system-wide, try apt install
    python3-xyz, where xyz is the package you are trying to
    install.

    If you wish to install a non-Debian-packaged Python package,
    create a virtual environment using python3 -m venv path/to/venv.
    Then use path/to/venv/bin/python and path/to/venv/bin/pip. Make
    sure you have python3-full installed.

    If you wish to install a non-Debian packaged Python application,
    it may be easiest to use pipx install xyz, which will manage a
    virtual environment for you. Make sure you have pipx installed.

    See /usr/share/doc/python3.14/README.venv for more information.

note: If you believe this is a mistake, please contact your Python installation or OS distribution provider. You can override this, at the risk of breaking your Python installation or OS, by passing --break-system-packages.
hint: See PEP 668 for the detailed specification.
```
问AI，发现是不能直接装在系统python，需要先装虚拟环境。
装虚拟环境的时候发现`venv`模块也没装。
一切做完才装好`python -m pip install python-dotenv`

环境解决以后，又遇到了openai.notfounderror，问了AI，可能是模型名不对。
发现硅基流动的同一个模型不同地方提供的模型名不唯一。
改了模型名，发现还不行，原来是`load_dotenv()`不直接覆盖同名环境变量，加了`override=True`才好了

测试无密钥情况下，不知道报错原文在哪里

## S1_T04

### 看文档时的疑问或新知识

流式输出的response的delta，T03里好像没有
`getattr()`是新见的方法
`print()`里可以控制终端打印的颜色
`print()`的`flush`参数的作用
问了AI怎么流式输出到文件

### 用requests方式实现时的新知识

`iter_lines()`方法
示例里的delta代表什么
几种finish_reason的含义
用`traceback.format_exc()`捕获报错