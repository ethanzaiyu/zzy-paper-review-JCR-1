# ZZY JCR Q1 Review V3.0 · 论文投稿前证据核查

[主指令](../skills/zzy-paper-review-jcr-1/SKILL.md) · [研究设计指南](../skills/zzy-paper-review-jcr-1/references/study-designs.md) · [引文与复算规则](../skills/zzy-paper-review-jcr-1/references/evidence.md)

适合想先弄清“哪些结论站得住，哪些结论需要补证据”的作者。V3.0 延续 V2.0 的统一入口，更新时需同时替换 scripts 和 references。由旧版 `jcr-q1-review` 迁移时，安装统一版本并停用旧版。

## 安装与调用 / Installation

在支持 Skill Installer 的 Codex 中发送以下内容。也可以将 [完整目录](../skills/zzy-paper-review-jcr-1) 复制到项目的 `.agents/skills/` 下，保留子目录。

```text
请用 $skill-installer 安装 https://github.com/ethanzaiyu/zzy-paper-review-JCR-1/tree/main/skills/zzy-paper-review-jcr-1
```

在有权处理稿件的私有工作区内调用。不要把未发表的论文或审稿报告提交到这个公开仓库。只提供论文就能开始，有目标期刊、附录、数据或代码时可一起提供。

```text
$zzy-paper-review-jcr-1 请预审稿件。先指出决定投稿时机的问题，再给出每条结论的证据位置。区分改写、重新分析、补实验三类工作。保留原稿。
```

```text
$zzy-paper-review-jcr-1 只查引文。逐处核对原句和来源，标明读到了全文、摘要还是仅有题录。不能验证的单列。
```

```text
$zzy-paper-review-jcr-1 对照上轮问题表、回复信和修订稿，用原编号说明哪些问题还有证据缺口。
```

## 一次完整的预审

```text
$zzy-paper-review-jcr-1 请对项目中的主稿和补充材料做投稿前预审。先给出最影响投稿决定的一件事。核对原文短引和数据来源，复算关键结果，区分可保留的发现与超出证据的表述。按引用出现位置核对证据。输出中文报告、英文主要意见和 Excel 整改表。不修改原文件。无法核验的部分列明范围。
```

- 有目标期刊时加上全名、稿件类型、年份和学科类别，必要时提供有权使用的期刊说明。
- 全程不联网时加上“只用本地材料，不调用外部服务”。此时创新性只能相对提供的研究评价。
- 需要盲审时开新会话，仅提供稿件和必要的补充材料。需要复核时再附上一轮意见、回复和修订稿。受邀审稿须先确认期刊许可。
- 注意区分“已运行原程序”“用原始数据独立复算”“按汇总值重算”“只读代码”。要求作者增补验证之前，先判断是否能收窄结论。

## 两个离线练习 / Offline examples

以下是虚构短稿。可将每段单独交给 Skill，检查意见能否定位问题、给出可操作的修订建议，并说明证据边界。

**预测模型**　“同一台机器的一段记录被切成重叠 90% 的窗口，随机按窗口分配训练和测试。100 个测试窗口中，基线判对 80 个，新模型判对 90 个。相对提高 10%，可推广到不同工厂。”

核查重点是提高 10 个百分点，相对增幅为 12.5%。训练与测试可能共享原始信号。先分时段再切窗可评估同机跨时段表现。跨工厂结论还需要独立工厂的数据。

**定性访谈**　“一家公司 12 名自愿受访者中，9 人提到便利，3 人提到孤独。远程办公导致全行业满意度提高，离职率降低一半 [1]。所附 [1] 摘要仅调查通勤偏好，未收集离职信息。”

核查重点是便利与满意度的概念差异、因果和行业外推，以及引用能否支持具体数字。保留受访者的不同体验。不要把两类回答擅自视为互斥，也不要把摘要核对写成全文核查。

## English quick start

Install only the [zzy-paper-review-jcr-1 directory](../skills/zzy-paper-review-jcr-1) using the installer above or copy the entire directory under your private project's `.agents/skills/`. Provide a manuscript you are permitted to process. A journal name, data, scripts and earlier reviews are optional. For a fresh read, omit earlier reviews.

```text
$zzy-paper-review-jcr-1 Review this manuscript in English. Identify the strongest defensible contribution, challenge the central claims, and give a location, minimum repair and acceptance check for each major issue. Leave the original unchanged.
```

To check the installation, try the [synthetic example](../examples/paper.md) in a private workspace. Only provide the manuscript to the reviewer for a blind attempt. Compare its response against the [worked review](../examples/review.md) afterwards.

For the deterministic demonstration run `python3 examples/demo.py demo-run` from the repository root. It tests extraction, anchoring, calculation and tabulation with prepared example judgments. It does not invoke an LLM. Use a new output directory each time. The optional `--excel` flag needs openpyxl. The PDF text index needs pypdf. These tools are optional, and none of them should be given a confidential manuscript unless its use is authorized.

The full review links claims to evidence and ranks findings from P0 (blocking) to P3 (presentation). Ask for a focused novelty check, citation audit, numerical check or revision review when needed. Literature access and computation depend on available tools. The skill distinguishes summary arithmetic from reproduction using original inputs. It cannot certify a journal quartile without a verifiable record or predict acceptance.

For confidential peer review, first confirm that the journal permits the intended use. Never post unpublished material to this repository or its issues.
