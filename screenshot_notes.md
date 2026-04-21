# 运行截图整理说明

## 建议保留的截图

1. 题目样例运行截图
2. 含 `eps` 链样例运行截图
3. 死状态转移省略样例运行截图
4. `python -m unittest tests.py -v` 测试通过截图

## 可直接使用的命令

### 1. 题目样例

```powershell
Get-Content .\samples\assignment_sample.txt
python .\main.py .\samples\assignment_sample.txt
```

### 2. `eps` 链样例

```powershell
Get-Content .\samples\eps_chain.txt
python .\main.py .\samples\eps_chain.txt
```

### 3. 死状态转移省略样例

```powershell
Get-Content .\samples\dead_transition.txt
python .\main.py .\samples\dead_transition.txt
```

### 4. 单元测试

```powershell
python -m unittest tests.py -v
```

## 建议截图方式

每组样例建议按下面顺序操作，这样截图里既有输入也有输出：

1. 先执行 `Get-Content`，在终端中展示输入文件内容。
2. 再执行 `python .\main.py <样例路径>`，展示程序输出。
3. 截图时把上面的输入和下面的输出一起截进去。

如果终端窗口不够高，可以分成两张图：

1. 第一张截图保留输入文件内容。
2. 第二张截图保留运行命令和输出结果。

## 截图时建议包含的信息

- 命令行输入命令
- 输入样例内容
- 完整输出结果
- 当前项目目录路径
- 测试通过总数

## 说明文字模板

### 题目样例截图说明

程序输出与指导手册样例完全一致，说明子集构造、状态编号和输出格式均正确。

### `eps` 链样例截图说明

该样例说明程序能够先对初始状态求 `eps`-closure，并在每次 `move` 之后继续求闭包。

### 死状态样例截图说明

该样例中不存在指向空集的输出行，说明死状态转移已按要求省略。

### 单元测试截图说明

测试覆盖了 `epsilon_closure`、子集构造、接受状态排序、死状态省略和输入解析等关键逻辑，结果全部通过。
