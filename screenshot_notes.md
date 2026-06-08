# 运行截图整理说明

建议保留以下截图：

1. CFG 样例输入和输出。
2. PDA 样例输入和输出。
3. 单元测试全部通过。

## CFG 样例

```powershell
Get-Content .\samples\cfg_sample.txt
python -B .\main.py cfg .\samples\cfg_sample.txt
```

## PDA 样例

```powershell
Get-Content .\samples\pda_sample.txt
python -B .\main.py pda .\samples\pda_sample.txt
```

## 单元测试

```powershell
python -B -m unittest tests.py -v
```

截图中建议包含：

- 当前项目目录路径。
- 输入样例内容。
- 运行命令。
- 完整输出。
- 单元测试通过数量。
