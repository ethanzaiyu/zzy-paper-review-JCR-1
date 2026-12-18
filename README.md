# zzy-paper-review-JCR-1 · V2.0

**统一入口**　原 `jcr-q1-review` 已并入 `zzy-paper-review-jcr-1`。已有旧版的用户请更新完整技能目录，并停用旧入口以避免重复触发。请保留自己的修改和历史报告。

[双语示例与迁移说明](docs/jcr-q1-review.md) · [证据核查规程](skills/zzy-paper-review-jcr-1/references/evidence.md) · [CSV / Excel 工具](skills/zzy-paper-review-jcr-1/references/tools.md)

## 八个审稿模块

| 编号 | 模块 | 关键产出 |
|---|---|---|
| 01 | 主编初筛 | 选刊适配和首要风险 |
| 02 | 创新查新 | 相近研究与实际增量 |
| 03 | 科学问题与理论 | 主张、假设与推导 |
| 04 | 研究设计 | 实验、模拟或其他适用设计的验证边界 |
| 05 | 数据与复现 | 原值、复算值、误差和验证层级 |
| 06 | 引文审计 | 逐处核对来源和支持程度 |
| 07 | 反方复核 | 竞争解释及可区分的检验 |
| 08 | 返修复核 | 回复信与修订稿逐项验收 |

完整预审默认运行 01–07。也可指定模块，例如 `$zzy-paper-review-jcr-1 只做 05 和 06，输出核查表与未验证事项。`

## 概述

面向 JCR 一区期刊的跨学科论文审稿 Skill，支持中文与英文。适合作者投稿前自审、模拟同行评审、获准的期刊审稿，以及逐条核查返修稿与回复信。

[查看 SKILL.md](skills/zzy-paper-review-jcr-1/SKILL.md) · [按研究设计核查](skills/zzy-paper-review-jcr-1/references/study-designs.md) · [中英文报告示例](skills/zzy-paper-review-jcr-1/references/reports.md)

## 在 Codex 中安装

把下面这句话发给 Codex 即可使用 [Skill Installer](https://github.com/openai/skills/blob/main/skills/.system/skill-installer/SKILL.md) 安装。

```text
请用 $skill-installer 从 https://github.com/ethanzaiyu/zzy-paper-review-JCR-1/tree/main/skills/zzy-paper-review-jcr-1 安装这个技能。
```

安装后在下一轮对话输入 `$zzy-paper-review-jcr-1`。如果列表尚未刷新，可以[重启 Codex](https://developers.openai.com/codex/skills/)。其他支持 Agent Skills 的工具可按各自的安装方式导入整个 [zzy-paper-review-jcr-1 文件夹](skills/zzy-paper-review-jcr-1)，保留其中的相对路径。

## 从自己的论文开始

附上你有权使用的稿件，按需说明目标期刊、稿件版本和输出语言。只提供摘要也可以，结论会限定在已提供的材料内。

**投稿前自审**

```text
$zzy-paper-review-jcr-1 这是我准备投稿的论文。请先指出最值得保留的贡献，再按影响排序列出投稿前必须解决的问题。每条标注原文位置，给出最低修改要求和验收依据。用中文回复。
```

**英文模拟初审**

```text
$zzy-paper-review-jcr-1 Simulate a first-round review of my manuscript. Write the author report in English. Put your recommendation and rationale in a separate note to the editor. Distinguish essential revisions from optional extensions.
```

**返修复核**

```text
$zzy-paper-review-jcr-1 对照上一轮意见、回复信和修订稿，保留原编号逐条核查。标记已解决、部分解决、未解决或无法核实，最后只列仍需处理的事项。
```

## 评审会具体到哪一步

假设一篇论文在摘要中声称准确率从 91% 升至 94%，并能推广到任意新设备。方法部分说明，研究者把来自同一批设备的重叠时间窗随机分组。审稿意见可以这样写。

> **跨设备验证（摘要末句、方法 §2.3）**  
> 目前的划分可能使同一设备的重叠信号同时出现在训练集与测试集。请报告两组设备编号的交集。若存在重叠，保留跨设备结论需要按设备分组重测，并用相同划分比较基线。若实际应用只涉及已观测设备，请相应限定结论，并说明如何处理时间窗重叠。
>
> **提升幅度（摘要结果句）**  
> 准确率增加了 3 个百分点。以 91% 为基准，相对提升约为 3.3%。

技能还覆盖工程试验、数值模拟、观察研究、随机试验与诊断、理论推导、定性研究、人文阐释、证据综合和混合方法。不同类型使用不同的证据要求。

## 使用边界

- **期刊分区**　[Clarivate 的分区说明](https://supportcenter.clarivate.com/s/article/Journal-Citation-Reports-Quartile-rankings-and-other-metrics?language=en_US)按学科类别和期刊排名确定四分位。[JCR 指标的适用范围](https://clarivate.com/academia-government/scientific-and-academic-research/research-funding-analytics/journal-citation-reports/)是期刊层面。本技能按论文证据和目标期刊要求给出建议，不预测录用概率。
- **受邀审稿**　在提供任何保密材料之前，先核对目标期刊对工具、上传、分析、写作与披露的规定。可参考 [COPE 同行评审伦理指南](https://doi.org/10.24318/cope.2019.1.9) 和 [Springer Nature 的审稿人 AI 使用说明](https://group.springernature.com/gp/group/ai/ai-guidance-for-researchers-editors-reviewers)。实际适用范围以目标期刊当前规定为准。审稿人须独立判断并核实草稿。
- **资料安全**　请勿将未公开稿件、评审意见、回复信或原始数据上传至本公开仓库或其 Issues。可选脚本只读取按模板整理的 CSV，默认离线。联网查询仅发送获准公开的 DOI。Excel 导出和离线测试需要 openpyxl。在仓库根目录执行 `python3 tests/test_audit.py` 进行离线自检。
