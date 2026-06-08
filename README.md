# 理论计算机科学基础课程实验（二）

实验二内容：

1. 消除上下文无关文法中的 `eps` 产生式、单产生式和无用符号。
2. 将下推自动机构造为等价上下文无关文法。
3. 将 PDA 输出的等价 CFG 再进行文法变换，得到没有 `eps` 产生式、单产生式和无用符号的 CFG。

## 文件结构

- `model.py`：CFG、PDA 和 PDA 转移的数据结构。
- `parser.py`：CFG/PDA 文本输入和 JSON 输入解析。
- `grammar_transform.py`：CFG 变换算法。
- `pda_to_cfg.py`：PDA 到 CFG 的等价构造算法。
- `output.py`：CFG 输出格式化。
- `main.py`：命令行入口。
- `tests.py`：单元测试。
- `samples/cfg_sample.txt`：实验文档给出的 CFG 样例。
- `samples/pda_sample.txt`：实验文档给出的 PDA 样例。
- `report_draft.md`：实验报告草稿。
- `screenshot_notes.md`：运行截图整理说明。

## CFG 输入格式

```text
CFG
variables: S A B C D
terminals: a b c d
start: S
productions:
S -> a | bA | B | ccD
A -> abB | eps
B -> aA
C -> ddC
D -> ddd
```

右部可以写成空格分隔形式，如 `b A`，也可以写成实验文档中的紧凑形式，如 `bA`、`ccD`、`ddd`。空串统一写为 `eps`。

## PDA 输入格式

```text
PDA
states: q0 q1
input_symbols: a b
stack_symbols: B z0
start_state: q0
start_stack: z0
accept_states:
transitions:
q0 b z0 -> q0 Bz0
q0 b B -> q0 BB
q0 a B -> q1 eps
q1 a B -> q1 eps
q1 eps B -> q1 eps
q1 eps z0 -> q1 eps
```

其中转移格式为：

```text
当前状态 输入符号 栈顶符号 -> 下一状态 入栈串
```

`eps` 可用于输入空串或入栈空串。当前实现按空栈接受的标准构造生成等价 CFG。

## 运行

CFG 变换：

```powershell
python -B .\main.py cfg .\samples\cfg_sample.txt
```

PDA 到 CFG，并继续规约：

```powershell
python -B .\main.py pda .\samples\pda_sample.txt
```

从标准输入读取：

```powershell
Get-Content .\samples\cfg_sample.txt | python -B .\main.py cfg --stdin
```

## 测试

```powershell
python -B -m unittest tests.py -v
```

测试覆盖：

- 实验文档 CFG 样例的 `eps` 产生式消除。
- 单产生式消除。
- 无用符号删除。
- 开始符号可推出空串时的语言保持。
- 实验文档 PDA 样例的解析、等价 CFG 构造和二次规约。

## 说明

如果原文法的开始符号可以推出空串，则完全等价的文法必须保留开始符号的一条 `eps` 产生式；否则无法保持原语言中的空串。本程序在这种情况下只允许新的开始符号保留 `eps`，其余变量不会保留 `eps` 产生式。
