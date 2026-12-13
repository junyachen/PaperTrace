# PaperTrace · CCF-A Paper

**从实验结果写到论文结论，再从结论查回证据。** 面向中文讨论、英文成稿的计算机实证论文，覆盖实验设计、主表与消融、Draw.io 制图、英文写作、模拟评审和 rebuttal。

*PaperTrace is a Codex skill for empirical CS papers, with paired prediction checks, reproducible tables and editable Draw.io figures.*

[快速试用](#快速试用) · [核心特色](#核心特色) · [与现有写作技能的区别](#与现有写作技能的区别) · [Draw.io 制图](#drawio-制图) · [安装](#安装) · [完整工作流](skills/ccf-a-paper/SKILL.md)

假设作者问，**“主表提高了，可以说历史信息在两个数据集上都有用吗？”**  
这套 Skill 会分别检查完整模型与外部基线的差异、去掉历史信息后的变化，以及同一批样本上哪些决定被改对或改错。三个问题可能得到不同答案。

## 核心特色

| 特色 | 具体怎么用 | 你能拿到什么 |
| --- | --- | --- |
| 让创新点经得起简单对照 | 把“增加记忆模块”转化为“同一句回复放到不同历史中，是否需要不同决策” | 能否定机制假设的最小实验，以及结果不支持时的写法 |
| 主表、消融共用一份数据 | 预先声明数据集、方法、种子和指标方向，逐列寻找最强外部基线 | 两类表格、相对提升、并列名次、反超完整模型的变体 |
| 追踪平均分背后的变化 | 对齐样本、时间与真实标签，分别计数改对和改错 | 分数据集、种子和观察点的四格统计 |
| **用 Draw.io 画可修改的论文图** | 动机图展示问题，方法图把改进放进实际运算，保留作者手调的布局 | 两张原生 `.drawio` 源图、实际导出的 PNG 和连线结构检查工具 |
| 把写作与证据放在一起 | 每条贡献连接最近邻解释、公式、对照、结果文件与措辞边界 | [贡献核对表](skills/ccf-a-paper/assets/claims.tsv)、英文段落示例和分章节写法 |
| 按作者节奏推进 | “先评估”“只做开发集”“只改指定小节”“用我手改的图”分别处理 | 分析、实验或文件改动各有明确边界，支持版本回退和复核 |

## 与现有写作技能的区别

下表比较同一类任务的**交付重点**。各项目可组合使用，表中没有对其他工具做性能排名。

| 任务 | 其他工作流常见的切入点 | PaperTrace 在这一步增加的交付 |
| --- | --- | --- |
| “这段能写得更强吗” | 英文润色关注语气、结构和表达 | 先追到具体指标和对照，分别给出能写的结论、需缩小的范围，再改句子 |
| “创新够不够” | [Supervisor Skills](https://github.com/HKUSTDial/Supervisor-Skills) 提供选题、写作与审阅等分工明确的研究技能 | 把近期近邻、一个能推翻假设的对照、图中要改的运算和贡献句放在同一张核对表里 |
| “实验已经跑完了” | [ARIS](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) 覆盖研究计划、实验自动化与评审迭代 | 从现成 CSV 起步，原地核对同批样本得失，用同一个 full 行生成主表与消融表，并给出直接可用的结论边界 |
| “把模型图补一下” | 常见制图建议会给结构、配色和布局草案 | 提供可以打开修改的 Draw.io 文件，区分源图、导出图和论文中的最终尺寸，检查公式、端点与作者手改区域 |
| “从审稿人角度看” | 通常围绕稿件的问题清单展开 | 先限制在匿名稿可见的信息内，再对照内部证据，区分需要补写、补实验和收窄主张的问题 |

适合已有实验代码、日志、表格或初稿的研究者，也可以从一个新想法开始。它不会因模型名字更新就判定创新成立。针对具体会议，须核对当年、对应赛道的正式要求。本文中的段落长度与页数都是可选习惯。

## 快速试用

下载后在仓库根目录运行。示例为**完全合成的教学数据**，不需要 GPU、密钥或网络。以下命令使用 Python 3.10 或更新版本。

```sh
cd skills/ccf-a-paper
python scripts/tables.py assets/example/design.json assets/example/scores.csv --delta
python scripts/pairs.py assets/example/a.csv assets/example/b.csv
python scripts/drawio_check.py assets/example/revision.drawio assets/example/scorer.drawio
```

### 什么结论写得进论文

以下是随包示例的结果摘要。相对提升按每列最强外部基线的未舍入均值计算，方向已统一为正值表示变好。

| 数据集 | 指标 | 最强外部基线 | 完整模型 | 实际差值 | 相对提升 | 去掉历史信息 |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Example-A | Accuracy (%) ↑ | Lexical · 80.50 | **82.00** | +1.50 pp | +1.86% | 80.00 |
| Example-A | Latency (ms) ↓ | Lexical · 4.00 | 5.00 | +1.00 ms | −25.00% | 4.00 |
| Example-B | Accuracy (%) ↑ | Encoder · 80.00 | 79.50 | −0.50 pp | −0.63% | **80.00** |
| Example-B | Latency (ms) ↓ | Lexical · 4.00 | **3.80** | −0.20 ms | +5.00% | **3.80** |

实际差值按完整模型减去最强外部基线计算，pp 表示百分点。时延差为正表示更慢。在 Example-A 上，完整模型比最强外部基线高 **1.50 个百分点**，去掉历史后则下降 **2.00 个百分点**。这两个差值回答不同问题。Example-B 上去掉历史后准确率反升 0.50 个百分点。此时可以写出下面这段英文。

> We examine whether the benefit of context transfers across collections. Removing context lowers accuracy by 2.00 percentage points on Example-A but raises it by 0.50 points on Example-B. The observed benefit is therefore specific to Example-A in this comparison.

另一份独立的六样本练习中，B 相对 A 改对 2 个、改错 1 个，两者都对 2 个、都错 1 个。净增 1 个正确预测，并不能替代对那次新增错误的检查。数据条件不一致、样本缺失或重复时，工具会停止对应的核算。详见[输入格式、算法及边界](skills/ccf-a-paper/references/tools.md)。

## Draw.io 制图

我们使用 **Draw.io（diagrams.net）** 绘制动机图和方法图。下图由桌面版从仓库中的源文件导出。图内文字、形状、图标和连线可以单独编辑。统计曲线与耗时图则建议从实验数据用代码生成。

### 图 1 · 为什么要看上文

乘客两次都回复 “Yes, please.”。一次是在确认改签，另一次是在确认退款。把短答固定、只改变上文，读者就能看见当前轮信息的局限。这里画的是目标意图，不能当成模型实测结果。

[![相同的简短回复在两种上文中对应不同意图](docs/revision.png)](skills/ccf-a-paper/assets/example/revision.drawio)

[打开动机图源文件](skills/ccf-a-paper/assets/example/revision.drawio) · [查看 PNG](docs/revision.png)

### 图 2 · 方法究竟改了哪里

同一例子延伸到模型图。左侧编码历史和当前回复，中部展示如何逐维混合，右侧输出类别分布。色块仅示意权重。可以只替换中间运算，用固定融合检验学习门的必要性，同时保留两端结构。

[![历史与当前回复经上下文门逐维融合，送入分类器](docs/scorer.png)](skills/ccf-a-paper/assets/example/scorer.drawio)

[打开方法图源文件](skills/ccf-a-paper/assets/example/scorer.drawio) · [查看 PNG](docs/scorer.png) · [图文、公式与导出检查](skills/ccf-a-paper/references/figures.md)

在 Draw.io 中打开下载的源文件，优先修改模块内部。沿用作者已调整的节点位置、字号和连接关系。导出后再放到论文栏宽下检查。脚本能发现失联端点和重复 ID，字体替换、箭头拥挤和公式位置仍要看实际渲染。

## 安装

从 GitHub 下载 ZIP 并解压，或用 Git 获取仓库。

```sh
git clone https://github.com/junyachen/PaperTrace.git
cd PaperTrace
```

仓库名为 **PaperTrace**，安装后使用的技能名为 `$ccf-a-paper`。

只复制 [skills/ccf-a-paper](skills/ccf-a-paper) 整个目录到当前客户端的技能目录。使用 Codex 时，常见个人安装位置为 `$CODEX_HOME/skills/ccf-a-paper`，未设置 `CODEX_HOME` 时可用 `~/.codex/skills/ccf-a-paper`。若已有同名版本，先比较本地修改。重新打开会话后可用以下提示。

```text
$ccf-a-paper 先从两位大同行和三位小同行的视角检查贡献。只给最影响判断的三点，不改稿。

$ccf-a-paper 固定训练量和开发集，比较当前轮、简单历史、同参数单路和完整模型。
单列改对、改错和末轮保持情况。先不动测试集与论文。

$ccf-a-paper 只重写引言。第三段围绕图 1 的例子解释难点，第四段对应方法。
每个贡献都要能找到公式或实验支撑。

$ccf-a-paper 在我修改过的 Draw.io 源图上，只改中间的状态更新。
保留布局和图标，对照正文公式，导出后按双栏实际宽度检查。
```

使用写作指令无需安装额外 Python 包。可选的 `layout.py` 依赖 `pdfplumber`，仅用于英文 PDF 短尾行初筛。Draw.io Desktop 与 LaTeX 编译环境按需准备。工具不会代替模型训练、原始数据核验、文献外部查证或人工读图。

## 分阶段使用

[实验设计](skills/ccf-a-paper/references/experiments.md) · [英文论文写作](skills/ccf-a-paper/references/writing.md) · [组内风格](skills/ccf-a-paper/references/style.md) · [图表设计](skills/ccf-a-paper/references/figures.md) · [审稿、投稿与 rebuttal](skills/ccf-a-paper/references/review.md)

在仓库根目录运行 `python -m unittest discover -s tests -v` 可验证示例、输入校验、方向、并列、配对和图结构。用真实论文时把数据留在私有工程，勿将未公开稿件和原始预测放入本仓库。

## 设计来源

这套流程来自多轮实证论文协作中的具体问题。感谢 [HKUSTDial / Supervisor Skills](https://github.com/HKUSTDial/Supervisor-Skills) 与 [ARIS](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) 在选题、论文组织、实验和研究评审上的启发。仓库中的说明、脚本、教学数据与 Draw.io 图均为本项目重新编写或绘制，可独立使用，无需先安装上述项目。
