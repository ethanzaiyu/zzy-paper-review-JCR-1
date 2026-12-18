<picture>
  <source media="(max-width: 600px)" srcset="docs/assets/cover-mobile.svg">
  <img src="docs/assets/cover.svg" width="100%" alt="ZZY Paper Review · JCR Q1 论文预审与返修复核 · Codex Skill v3.0">
</picture>

<p align="center">
  <a href="#快速开始"><strong>快速开始</strong></a> ·
  <a href="examples/review.md">审稿示例</a> ·
  <a href="docs/jcr-q1-review.md">使用指南</a> ·
  <a href="docs/jcr-q1-review.md#english-quick-start">English</a>
</p>

**ZZY Paper Review** 在 Codex 中预审中英文论文。每条主要意见都附有原文位置、证据、改法和验收标准。

## 审稿示例

> **原稿摘要**　“新方法准确率相对提升 10%，可推广到不同工厂。”

表 1 显示，两种方法分别判对 80 和 90 个窗口。方法部分写明，100 个窗口来自同一台设备。

- **核对数字**　准确率提高了 **10 个百分点**，相对增幅为 **12.5%**。
- **限定结论**　可以保留这台设备上的结果。若要推广到其他工厂，还需独立验证。

[完整报告 →](examples/review.md)　[原稿](examples/paper.md) · [整改表](examples/findings.csv) · [引文表](examples/citations.csv)

## 快速开始

**1. 安装**　在 Codex 中发送这段指令。

```text
请用 $skill-installer 从以下 GitHub
仓库的 main 分支安装指定目录。
ethanzaiyu/zzy-paper-review-JCR-1
skills/zzy-paper-review-jcr-1
```

[查看安装目录](skills/zzy-paper-review-jcr-1) · [手动安装与旧版迁移](docs/jcr-q1-review.md#安装与更新)

**2. 预审**　在有权处理论文的私有工作区打开稿件，复制下面的提示词。

```text
$zzy-paper-review-jcr-1
请用中文预审当前稿件，保留原稿。
先指出核心贡献和最影响投稿的问题。
复算关键结果，逐处核对引文。
单列未能核实的内容。
区分改写、重分析和补实验。
给出每项修改的验收办法。
输出审稿报告和 Excel 整改表。
```

只想查一项？试试[核对引文](docs/jcr-q1-review.md#核对引文)、[复算数据](docs/jcr-q1-review.md#复算数据)或[复核返修稿](docs/jcr-q1-review.md#复核返修稿)。

## 按需使用

<details>
<summary><strong>8 个审稿模块</strong> · 从选刊到返修</summary>

完整预审选择 01–07 中适用的模块。专项任务可以直接说“只做 05 和 06”。复审时用 08。

| 模块 | 要回答的问题 |
| --- | --- |
| 01 主编初筛 | 目标期刊的读者为什么关心这项发现？ |
| 02 创新查新 | 和最接近的研究相比，哪些贡献有直接证据？ |
| 03 科学问题与理论 | 反例推翻了命题，还是暴露了证明的漏洞？ |
| 04 研究设计 | 样本、对照和验证条件允许怎样的推断？ |
| 05 数据与复现 | 分母、容差或不确定性会改变主要结果吗？ |
| 06 引文审计 | 同一篇文献在不同位置分别支持了哪句话？ |
| 07 反方复核 | 哪种证据会让审稿人撤回批评？ |
| 08 返修复核 | 回复信中的承诺是否落实到正文、图表和附录？ |

[研究设计](skills/zzy-paper-review-jcr-1/references/study-designs.md) · [决定性检验](skills/zzy-paper-review-jcr-1/references/decision-tests.md) · [报告格式](skills/zzy-paper-review-jcr-1/references/reports.md)

</details>

<details>
<summary><strong>4 个本地工具</strong> · 定位、回查、复算与导出</summary>

| 工具 | 用途 |
| --- | --- |
| [locate.py](skills/zzy-paper-review-jcr-1/scripts/locate.py) | 为 DOCX、PDF 文本层、MD、TXT 和 TeX 建立带版本摘要的索引。 |
| [verify.py](skills/zzy-paper-review-jcr-1/scripts/verify.py) | 重读原稿，核对版本、位置和短引。 |
| [recompute.py](skills/zzy-paper-review-jcr-1/scripts/recompute.py) | 从整理好的输入复算均值、样本标准差、MAE、RMSE、准确率和比例变化。 |
| [audit.py](skills/zzy-paper-review-jcr-1/scripts/audit.py) | 检查书目编号、引文标签、容差、量纲向量和问题表，导出 CSV 或 Excel。 |

扫描页、图表、公式与批注需对照原件。复算前确认分母、配对、排除规则和单位。引文能否支持论点仍需阅读上下文。脚本默认离线，不含联网查新、OCR 或沙箱。仅对已公开并获准查询的 DOI 启用 `--crossref`。

[工具说明](skills/zzy-paper-review-jcr-1/references/tools.md) · [复算规则](skills/zzy-paper-review-jcr-1/references/recompute.md) · [离线演示与测试](examples/README.md#离线演示)

</details>

## 试用与评测

- [跑一次离线演示](examples/README.md)　用虚构短稿复算封面上的 12.5%，查看核对记录和 Excel 输出。
- [挑一道短稿试审](benchmarks/README.md)　12 道题涵盖压电俘能、跨桥验证、因果推断、质性访谈和返修核对等。

> [!IMPORTANT]
> 请勿将未发表稿件、数据或评审记录提交到公开仓库、Issues 或外部检索服务。受邀审稿须先核实期刊许可范围。JCR Q1 取决于年份和学科类别，不能用来预测录用率。

[Skill 源码](skills/zzy-paper-review-jcr-1/SKILL.md) · [核查规则](skills/zzy-paper-review-jcr-1/references/evidence.md) · [Clarivate JCR](https://clarivate.com/academia-government/scientific-and-academic-research/research-funding-analytics/journal-citation-reports/) · [COPE 审稿伦理](https://doi.org/10.24318/cope.2019.1.9)
