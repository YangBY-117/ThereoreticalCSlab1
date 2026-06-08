# 实验二报告草稿

## 1. 实验名称

上下文无关文法变换与下推自动机到上下文无关文法的构造

## 2. 小组成员与分工

- 杨博宇：总体框架设计、主程序入口、模块联调与最终整合。
- 李正：CFG/PDA 输入格式设计与解析模块实现。
- 牛浩凯：CFG 变换算法实现，包括消除 `eps` 产生式、单产生式和无用符号。
- 胡杨：PDA 到 CFG 构造、测试样例整理、实验报告和运行结果记录。

学号可在最终提交前补充。

## 3. 实验环境

- 操作系统：Windows
- 编程语言：Python 3
- 运行方式：命令行运行 `main.py`
- 测试方式：`python -B -m unittest tests.py -v`

主要文件：

- `model.py`：定义 `CFG`、`PDA`、`PDATransition`。
- `parser.py`：解析 CFG 和 PDA 输入。
- `grammar_transform.py`：实现文法变换算法。
- `pda_to_cfg.py`：实现 PDA 到 CFG 的标准构造。
- `output.py`：统一输出格式。
- `main.py`：程序入口。
- `tests.py`：自动化测试。

## 4. 程序设计思路

程序分为两条主流程。

CFG 变换流程：

```text
parse_cfg_input -> simplify_cfg -> format_cfg
```

其中 `simplify_cfg` 内部依次执行：

```text
eliminate_epsilon_productions
-> eliminate_unit_productions
-> remove_useless_symbols
```

PDA 转 CFG 流程：

```text
parse_pda_input -> convert_pda_to_cfg -> simplify_cfg -> format_cfg
```

先根据 PDA 构造等价 CFG，再把该 CFG 作为输入继续执行文法变换。

## 5. 核心算法

### 5.1 消除 eps 产生式

先计算所有可空变量。若某个变量可以直接推出 `eps`，或某个产生式右部全部由可空变量组成，则该变量为可空变量。

对每条非空产生式 `A -> X1 X2 ... Xn`，枚举其中可空变量是否被删除，生成新的右部。例如 `S -> b A` 且 `A` 可空，则生成：

```text
S -> b A
S -> b
```

如果开始符号可推出空串，为保持语言等价，程序会创建新的开始符号，并只在新开始符号处保留一条 `eps` 产生式。

### 5.2 消除单产生式

单产生式形如 `A -> B`，其中 `A`、`B` 都是变量。程序先计算每个变量通过单产生式可以到达的变量闭包，然后把闭包中变量的非单产生式复制到原变量下，最后删除所有单产生式。

### 5.3 删除无用符号

无用符号包括两类：

1. 不能推出终结符串的非生成变量。
2. 从开始符号出发不可到达的变量。

程序先求生成变量集合，再求可达变量集合，最后只保留同时生成且可达的变量和相关产生式。

### 5.4 PDA 到 CFG

对 PDA 中的状态 `p`、栈符号 `A`、状态 `q`，构造变量：

```text
[p,A,q]
```

该变量表示：从状态 `p` 出发，栈顶为 `A`，读入某个串后到达状态 `q`，并把该栈顶符号弹出。

开始符号为 `S`，对于所有状态 `q` 加入：

```text
S -> [q0,z0,q]
```

对于转移：

```text
delta(p, a, A) = (r, B1 B2 ... Bk)
```

对所有中间状态组合生成：

```text
[p,A,qk] -> a [r,B1,q1] [q1,B2,q2] ... [q(k-1),Bk,qk]
```

若入栈串为空，则生成：

```text
[p,A,r] -> a
```

其中 `a` 也可以是 `eps`。

## 6. 输入与输出格式

CFG 输入见 `samples/cfg_sample.txt`。运行命令：

```powershell
python -B .\main.py cfg .\samples\cfg_sample.txt
```

PDA 输入见 `samples/pda_sample.txt`。运行命令：

```powershell
python -B .\main.py pda .\samples\pda_sample.txt
```

程序输出统一包括变量集合、终结符集合、开始符号和产生式集合。

## 7. 测试用例

### 7.1 CFG 样例

输入：

```text
S -> a | bA | B | ccD
A -> abB | eps
B -> aA
C -> ddC
D -> ddd
```

输出规约后文法：

```text
S -> a | a A | b | b A | c c D
A -> a b B
B -> a | a A
D -> d d d
```

其中 `A -> eps` 被消除，`S -> B` 被消除，变量 `C` 因不可生成终结符串而被删除。

### 7.2 PDA 样例

输入为实验文档给出的 PDA：

```text
q0 b z0 -> q0 Bz0
q0 b B -> q0 BB
q0 a B -> q1 eps
q1 a B -> q1 eps
q1 eps B -> q1 eps
q1 eps z0 -> q1 eps
```

程序先输出由 PDA 构造的等价 CFG，再输出规约后的 CFG。规约结果中不含非开始符号的 `eps` 产生式，不含单产生式，也不含无用符号。

### 7.3 自动测试

运行：

```powershell
python -B -m unittest tests.py -v
```

测试覆盖实验文档两个样例以及若干边界情况，全部通过说明程序核心功能正确。

## 8. 改进思路

1. 可以增加 CFG 推导串的自动验证工具，用于对比变换前后在有限长度内的语言是否一致。
2. 可以增加图形化界面，展示可空变量、单产生式闭包、可达变量等中间结果。
3. 可以支持更多 PDA 输入记法，例如直接解析教材中的 `delta(q,a,A)={(p,BC)}` 形式。
