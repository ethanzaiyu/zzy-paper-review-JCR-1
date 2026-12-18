<img src="../docs/assets/mark.svg" width="18" height="18" alt="ZZY">　[首页](../README.md)　·　**指南**　·　[示例](../examples/README.md)　·　[评测](../benchmarks/README.md)

# 使用指南

[安装](#安装与更新) · [预审](#预审整稿) · [专项](#专项审稿) · [练习](#离线练习) · [English](#english-quick-start)

第一次使用时，准备一篇有权处理的论文就可以开始。目标期刊、补充材料、数据和代码按需提供。想先看看输出，可以读这份[模拟审稿报告](../examples/review.md)。

## 安装与更新

在支持 Skill Installer 的 Codex 中发送以下内容。也可直接提供[完整安装链接](https://github.com/ethanzaiyu/zzy-paper-review-JCR-1/tree/main/skills/zzy-paper-review-jcr-1)。

```text
请用 $skill-installer 从以下 GitHub
仓库的 main 分支安装指定目录。
ethanzaiyu/zzy-paper-review-JCR-1
skills/zzy-paper-review-jcr-1
```

<details>
<summary><strong>手动安装或从旧版迁移</strong></summary>

- **手动安装**　将 [zzy-paper-review-jcr-1 整个目录](../skills/zzy-paper-review-jcr-1) 复制到私有项目的 `.agents/skills/` 下。检查目录内有 `SKILL.md`、`agents/`、`scripts/` 和 `references/`。
- **从 V2.0 更新**　先备份本地修改，再替换同名目录。脚本与参考文件须同步更新，调用名保持不变。
- **从旧入口迁移**　安装统一版本后停用 `jcr-q1-review`，只保留一个活跃入口，避免重复触发。

</details>

## 预审整稿

在私有工作区打开稿件，发送以下提示词。只想做一项检查时，可以直接选用下方的专项指令。

```text
$zzy-paper-review-jcr-1
请预审主稿和补充材料，保留原件。
先说核心贡献和最影响投稿的问题。
逐项列出位置、证据和修改要求。
复算关键结果，逐处核查引文。
说明核查范围，标出待核实的内容。
区分改写、重分析与补实验。
为每项修改给出验收办法。
输出中文报告、英文主要意见
和 Excel 整改表。
```

| 情境 | 建议补充 |
| --- | --- |
| 已选期刊 | 期刊全名、稿件类型、年份、学科类别及可用的作者指南。 |
| 需要独立初读 | 开新会话，只提供原稿和必要附件，暂不附上以往意见。 |
| 限于本地材料 | 加一句“只用本地材料，不调用外部服务”。创新性评价限于已提供的研究。 |
| 期刊邀请审稿 | 在提供材料前，先确认期刊许可的工具、分析、撰写及披露范围。 |

> [!IMPORTANT]
> 不要把私稿、作者信息、索引或评审报告放进公开仓库或 Issues。只在获准环境内处理材料。脚本默认离线。使用 `--crossref` 前，先确认所有待查 DOI 均已公开且获准查询。

## 专项审稿

### 核对引文

```text
$zzy-paper-review-jcr-1
只做 06。按位置逐句核对引文来源。
分别标出读到了全文、摘要还是题录。
统计文献篇数和引用次数，单列待核项。
```

同一篇文献可以支持引言，却与讨论中的说法冲突。看[两次引用的判断](../examples/review.md#同一文献的两处引用)。

### 复算数据

```text
$zzy-paper-review-jcr-1
只做 05。核对关键表格与摘要中的数字。
列出输入、分母、单位、计算式和容差。
区分汇总值重算和原始数据复算。
无法复算的结果请列明缺什么。
```

阅读报告时，区分读过代码、运行过原程序、用原始数据独立复算和按汇总数重算。需要构造输入表时，参见[复算指南](../skills/zzy-paper-review-jcr-1/references/recompute.md)。

### 复核返修稿

```text
$zzy-paper-review-jcr-1
只做 08。核对原意见、回复信和修订稿。
保留原编号，逐项列出承诺与修改位置。
说明哪些已经解决、哪些仍缺证据，
以及下一轮应如何验收。
```

## 离线练习

两段材料均为虚构。每次只复制一段到新会话，完成评审后再展开核查要点。

### 预测模型

> 同一台机器的一段记录被切成重叠 90% 的窗口，随机按窗口分配训练和测试。100 个测试窗口中，基线判对 80 个，新模型判对 90 个。相对提高 10%，可推广到不同工厂。

<details>
<summary>核查要点</summary>

准确率提高 10 个百分点，相对增幅为 12.5%。训练与测试可能共享原始信号。先隔离时段再切窗，可评估同机跨时段表现。跨工厂结论还需要独立工厂的数据。

</details>

### 定性访谈

> 一家公司 12 名自愿受访者中，9 人提到便利，3 人提到孤独。远程办公导致全行业满意度提高，离职率降低一半 [1]。所附 [1] 摘要仅调查通勤偏好，未收集离职信息。

<details>
<summary>核查要点</summary>

保留受访者的不同体验。不要假定两类回答互斥。便利和满意度有区别，现有样本不足以支持全行业的因果结论。摘要没有提供离职率，不能据此支持“降低一半”。核查范围限于摘要。

</details>

[继续练习 12 道短稿 →](../benchmarks/README.md)

## English quick start

**Install** the [complete skill directory](../skills/zzy-paper-review-jcr-1) under `.agents/skills/` in a private project, or send this to Codex.

```text
$skill-installer
Install from GitHub, branch main.
Repo
ethanzaiyu/zzy-paper-review-JCR-1
Path
skills/zzy-paper-review-jcr-1
```

**Review** a manuscript you have permission to process. Include the target journal, data, scripts or supplements when useful. For a fresh read, leave out previous reviews.

```text
$zzy-paper-review-jcr-1
Review this manuscript in English.
Name the strongest defensible
contribution. Test the main claims.
For each major issue, give the
location, evidence, minimum fix
and acceptance check.
Flag unverified claims.
Leave the original unchanged.
```

**Read the report.** Findings range from P0 (blocking) to P3 (presentation). Check which results were recomputed from the underlying data and which used only reported totals. Ask for a focused novelty check, citation audit, numerical check or revision review as needed. Access to literature and computation depends on the available tools. A journal quartile requires a verifiable record and cannot predict acceptance.

**Try it privately.** Give the reviewer only the [synthetic manuscript](../examples/paper.md), then compare the response with the [worked review](../examples/review.md). For a separate, offline software demonstration, run `python3 examples/demo.py demo-run` from the repository root with a fresh output directory. It uses prepared judgments without calling a model. Excel export requires openpyxl and PDF text extraction requires pypdf.

For confidential peer review, confirm that the journal permits the intended use before sharing any material. Never post unpublished content in the repository or its issues.

---

[主指令](../skills/zzy-paper-review-jcr-1/SKILL.md) · [研究设计](../skills/zzy-paper-review-jcr-1/references/study-designs.md) · [核查规则](../skills/zzy-paper-review-jcr-1/references/evidence.md) · [工具说明](../skills/zzy-paper-review-jcr-1/references/tools.md)
