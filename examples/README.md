<img src="../docs/assets/mark.svg" width="18" height="18" alt="ZZY">　[首页](../README.md)　·　[指南](../docs/jcr-q1-review.md)　·　**示例**　·　[评测](../benchmarks/README.md)

# 审稿示例

一篇七行的虚构短稿，包含一个增幅计算问题、一处跨工厂外推和两次对同一来源的引用。

**[读原稿](paper.md)　·　[看审稿报告](review.md)　·　[查整改表](findings.csv)**

## 自己试审

在单独的私有工作区里只放 [paper.md](paper.md)，新开会话发送以下指令。得到回答后，再与[示例报告](review.md)对照。

```text
$zzy-paper-review-jcr-1
请只根据 paper.md 离线预审。
指出哪些结论可以保留，哪些需要修改。
列明原文依据，给出可直接使用的改写。
```

## 离线演示

若想看脚本怎样回查原文、复算和导出，使用 Python 3.9 或更高版本，从完整仓库根目录运行。Windows 可用 `py -3` 代替 `python3`。每次使用新输出目录。

```bash
python3 examples/demo.py demo-run
```

这条命令运行 [demo.py](demo.py)，使用预先整理的输入和评审判断，全程离线，不调用模型。

| 打开输出目录中的文件 | 预期看到 |
| --- | --- |
| `quotes.json` | 9 处短引全部命中。 |
| `data/calculations.json` | 两组分母均为 100，相对增幅为 12.5%。 |
| `checks.csv` | 报告值 10% 与复算值不符。这是演示预期发现的差异。 |

### 导出 Excel

可在独立的 Python 环境内安装可选依赖。首次安装可能需要联网。

```bash
python3 -m pip install openpyxl
python3 examples/demo.py demo-excel --excel
```

打开 `demo-excel/review.xlsx`。本例有四张工作表，依次为 Findings、Checks、Coverage 和 Citations。V2 的五类输入表仍可使用。V3 加入可选的 [citations.csv](citations.csv)，提供逐处引文判断时才会生成 Citations 表。

<details>
<summary><strong>查看输入文件和测试命令</strong></summary>

- [短稿](paper.md) 与 [计算输入](metrics.csv) 用于定位、回查和复算。
- [书目](refs.csv)、[引用位置](uses.csv) 和 [逐处判断](citations.csv) 对应同一篇文献在两处的不同用法。
- [问题清单](findings.csv) 对应报告中的 M1、M2、M3。

从仓库根目录运行回归测试。Excel 和 PDF 相关测试分别需要 openpyxl 和 pypdf。缺少相应依赖时，相关测试会跳过。

```bash
python3 -m pip install openpyxl pypdf
python3 -m unittest discover -s tests -v
```

[脚本与表格说明](../skills/zzy-paper-review-jcr-1/references/tools.md) · [复算规则](../skills/zzy-paper-review-jcr-1/references/recompute.md)

</details>

---

[试审更多短稿 →](../benchmarks/README.md)
