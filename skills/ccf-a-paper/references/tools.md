# 工具、输入与结果解释

下面命令均在安装后的 `ccf-a-paper` 目录运行。脚本接受本地文件，只读输入并写标准输出。示例使用 Python 3.10 及以上。Windows 终端可增加 `-X utf8`。前三种工具只使用 Python 标准库，最后一种需要 pdfplumber。

## 1. 一份结果生成两类表

```sh
python scripts/tables.py assets/example/design.json assets/example/scores.csv --sd --delta
python scripts/tables.py assets/example/design.json assets/example/scores.csv --format tex
```

在私有项目中复制 [design.json](../assets/example/design.json) 和 [scores.csv](../assets/example/scores.csv)。先定设计，再填结果。计划的 `protocol` 是可追溯的评测版本，`datasets` 与 `seeds` 是所需的字符串列表。`methods` 给出固定顺序及角色。`metrics` 按列列出 `max` 或 `min` 和单位。百分制使用 `%` 和 0–100 的值，不自动推断 0–1 与百分数。所有时间单位先统一。

CSV 的前四列是 `dataset,protocol,method,seed`，其余列按计划中的指标顺序。每行是一个种子的原始指标。缺行、未知方法、重复键、空值、非法百分数或跨协议混填都会停止。脚本要求各数据集、方法与种子构成完整格子。若实验本来就不具备相同条件，按协议分计划报告并说明缺失，禁止虚填种子。标签相同不保证数据、预算或实现确实相同，还要看配置和原始日志。

输出包含主表与单独的消融表。`full` 恰好一项，两表来自同一组数。`baseline` 至少一项，`ablation` 可选。均值按种子等权计算，`--sd` 给出样本标准差，单种子不计算。显示到两位小数，按显示值并列，最优加粗、第二个不同值下划线。若下划线在渲染器中不可见，检查 TeX 输出。相对提升使用未舍入的均值，并按每列最强外部基线计算，后者会标在输出中。

| 比较 | 计算 |
| --- | --- |
| 越大越好 | `100 × (full − best) / best` |
| 越小越好 | `100 × (best − full) / best` |
| 基线 ≤ 0 | 相对变化显示 n/a，改报绝对差值 |
| 82.00% 对 80.50% | 增加 1.50 个百分点，相对提升 1.86% |
| 5.00 ms 对 4.00 ms | 时延多 1.00 ms，相对改善 −25.00% |

`--delta` 另报原始差值 full − best。百分制的单位为 pp（百分点），时延为 ms 时，正差值表示更慢。相对提升则始终以正数表示改善。对有负值、没有自然比例零点或只适合绝对差的指标，去掉相对行，说明实际变化。TeX 输出是表格片段，按正文设置表题、引用、浮动体、标签和宽度。只在明确授权后写入论文。

## 2. 同一批样本改对和改错多少

```sh
python scripts/pairs.py assets/example/a.csv assets/example/b.csv
```

输入 [a.csv](../assets/example/a.csv) 和 [b.csv](../assets/example/b.csv) 的列名与顺序固定。用 `dataset,protocol,seed,item,point` 配对，`truth,pred` 为该观察点的真实类别和模型输出。键和真值必须一致，可打乱行序。未触发决策时按既定评测规则编码，不能擅自去掉。每个数据集、协议、种子与时点单独输出，不输出样本 ID。

示例与前面的汇总表是两项独立的合成练习。6 个样本中两者都对 2 个，B 相比 A 改对 2 个、改错 1 个，两者都错 1 个，准确率净增 16.67 个百分点。该输出衡量单一时点上的分类变化，不计算首告、证据命中或 F1。固定首告与可见前缀需先在原项目内对齐，不能只用相同的相对轮号替代。

## 3. 检查可编辑图

```sh
python scripts/drawio_check.py assets/example/revision.drawio assets/example/scorer.drawio
```

检查未压缩 XML 的页面、ID、父节点、连接线的两端。`free_ends` 为使用显式坐标的端点，手绘线条可能合理，移动模块后需要人工查看。`hidden` 仅统计显式隐藏项。`explicit_fonts` 不含默认字体与 HTML 内联样式。结构检查无法确认文字溢出、数学排版、匿名性或最终观感。务必遵循[制图交付步骤](figures.md)。

## 4. 初筛英文 PDF 短尾行

在有 pdfplumber 的本地 Python 环境运行。例如作者要在双栏正文第 1 至 9 页检查四词尾行时使用下列命令。

```sh
python scripts/layout.py paper.pdf --body-end 9 --min-words 4 --columns 2
```

按页内位置列出较长行后的短英文句末行，纵坐标从页面上方以 pt 计。`--body-end` 只控制检查范围，不强制正文长度。省略时用识别到的 References 或 Bibliography 标题估计边界。参考文献若在正文同页开始，请手动指定页码。单栏用 `--columns 1`。多栏浮动体、分词、数学、缩写、连字符和字体嵌入都会带来误报和漏报。无提示不代表版面合格。
