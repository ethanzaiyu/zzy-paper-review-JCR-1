# ZZY Paper Review · JCR Q1 V3.0

跨学科的 Codex 审稿技能。把影响投稿的每一条主要意见，追溯到稿件位置、证据与验收条件。支持中英文投稿前自审、模拟外审、获准的受邀审稿和返修复核。

[安装与中英文示例](docs/jcr-q1-review.md) · [Skill 源码](skills/zzy-paper-review-jcr-1/SKILL.md) · [示例审稿报告](examples/review.md) · [工具说明](skills/zzy-paper-review-jcr-1/references/tools.md) · [试审记录](benchmarks/trial.md)

> **一个常见陷阱**　同一篇文献的摘要能支持“实验室准确率 95%”，也可能明确否定“已完成 20 个现场部署”。因此每次引用都要回到对应句子。可在[虚构短稿](examples/paper.md)和[逐处核对表](examples/citations.csv)中查看具体例子。

## 在 Codex 中使用

发送下列安装指令。已安装 V2.0 时，先保留本地修改，再更新整个同名目录。仅保留一个活跃的统一入口，避免旧版 `jcr-q1-review` 被同时触发。

```text
请用 $skill-installer 安装 https://github.com/ethanzaiyu/zzy-paper-review-JCR-1/tree/main/skills/zzy-paper-review-jcr-1
```

在有权处理稿件的私有项目中调用。只有一篇论文也可以开始，按需附上目标刊名、补充材料、数据和代码。

```text
$zzy-paper-review-jcr-1 请预审当前稿件。先说最值得保留的贡献，再列影响投稿的主要风险。核对原文、复算关键数值、逐处核查引文，区分改文字、重分析与补实验。生成中文审稿报告和 Excel 整改表。保留原稿。
```

**English** · [Quick start](docs/jcr-q1-review.md#english-quick-start). Ask for a full submission review or select a module. The review distinguishes observed evidence from assumptions, missing material and optional work.

## 从判断到验收

| 模块 | 核心问题 |
|---|---|
| 01 主编初筛 | 期刊读者为什么关心这项发现？选刊风险和科学缺陷分别是什么？ |
| 02 创新查新 | 与最接近的已有研究相比，哪些贡献有直接证据？ |
| 03 科学问题与理论 | 反例推翻了命题，还是只暴露证明的漏洞？ |
| 04 研究设计 | 独立样本、对照、校准和验证条件能支持哪种推断？ |
| 05 数据与复现 | 输入、计算口径、容差和不确定性是否改变主要结果？ |
| 06 引文审计 | 每次引用读到了什么，能支持哪句话？ |
| 07 反方复核 | 哪种解释也能产生同一结果，什么证据会让审稿人撤回批评？ |
| 08 返修复核 | 回复信中的承诺是否落实到正文、图表和补充材料？ |

完整预审选择 01–07 中适用的部分。也可直接指定“只做 05 和 06”或“按 08 复核返修稿”。详见[研究设计](skills/zzy-paper-review-jcr-1/references/study-designs.md)、[决定性检验](skills/zzy-paper-review-jcr-1/references/decision-tests.md)和[报告格式](skills/zzy-paper-review-jcr-1/references/reports.md)。

## V3.0 的四个本地工具

| 工具 | 做什么 | 需要作者或评审判断的部分 |
|---|---|---|
| [locate.py](skills/zzy-paper-review-jcr-1/scripts/locate.py) | 对 DOCX、PDF 文本层、MD、TXT、TEX 建立带版本摘要的原文索引 | 扫描页、图、公式、批注及复杂表格需看原件 |
| [verify.py](skills/zzy-paper-review-jcr-1/scripts/verify.py) | 重新读取原稿，核对版本、定位和短引 | 原句命中后仍需判断上下文 |
| [recompute.py](skills/zzy-paper-review-jcr-1/references/recompute.md) | 从整理好的输入独立计算均值、样本标准差、MAE、RMSE、准确率、比例、百分点及相对变化 | 需先确认分母、配对、排除规则和单位 |
| [audit.py](skills/zzy-paper-review-jcr-1/scripts/audit.py) | 检查书目编号、引文标签、容差、量纲向量、问题表并导出 CSV 或 Excel | 不能凭 DOI 或标签推断科学支持，也不自动解析公式 |

V2 的五类输入表继续可用。V3 新增可选的 citations.csv。Excel 有 Findings、Checks、Coverage 三张表，有逐处引用判断时另有 Citations。检查记录里有差异时不代表脚本运行失败，务必复读结果。

## 离线跑一次

从完整仓库根目录执行。核心示例只需要 Python 3.9+。每次使用新的输出目录。

```bash
python3 examples/demo.py demo-run
python3 -m unittest discover -s tests -v
```

如需 Excel 和 PDF 测试，在独立环境安装 openpyxl 和 pypdf，未安装时相应测试会跳过。Windows 可用 `py -3` 代替 `python3`。

```bash
python3 -m pip install openpyxl pypdf
python3 examples/demo.py demo-excel --excel
```

演示使用预先整理的[输入](examples/metrics.csv)与[评审判断](examples/findings.csv)，不调用模型。预期命中 9 处短引，发现相对增幅应为 12.5% 而非 10%。两组分母同为 100，可直接用判对数 80、90 复算。示例展示如何追溯同一来源的两次引用。若要独立测试模型，只给它 [paper.md](examples/paper.md)，完成后再与示例比较。

## 质量与边界

- [12 道离线短稿](benchmarks/cases.md)和[评分判据](benchmarks/rubric.md)分开保存。覆盖压电俘能、跨桥验证、因果推断、质性访谈、证据合并、返修核对等。试审和软件回归测试不能替代真实外审。
- JCR Q1 是期刊在特定年份与学科下的分区。不要据此估算录用率。参见 [Clarivate JCR](https://clarivate.com/academia-government/scientific-and-academic-research/research-funding-analytics/journal-citation-reports/)。
- 不把论文、原始数据、索引、审稿材料或个人信息提交到公开仓库、Issues 或外部检索。受邀审稿须先核实期刊允许使用的具体范围。[COPE 审稿伦理指南](https://doi.org/10.24318/cope.2019.1.9)
- 脚本默认离线。启用 `--crossref` 前确认全部 DOI 已公开、允许查询。检索和科研判断由使用环境与评审者完成。脚本没有内置联网查新、OCR 或沙箱。
