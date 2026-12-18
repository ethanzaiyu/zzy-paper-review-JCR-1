# 核查工具

使用 Python 3.9+。在私有工作区建立输入目录，按需要提供以下 UTF-8 CSV。首行字段与顺序如下，含逗号的单元格用双引号括起。先逐项对照原稿再运行，保留来源和单位。脚本不直接解析论文。

| 文件 | 首行 | 约定 |
|---|---|---|
| refs.csv | id,doi | 文献唯一编号及公开 DOI，允许无 DOI |
| uses.csv | location,id | 每次引用一行，组合引文拆分。配合 refs.csv 使用 |
| numbers.csv | location,reported,computed,tolerance | 原值、独立复算值、预先设定的非负绝对容差，统一单位，十进制数 |
| dimensions.csv | location,left,right | 分别推导等式两侧的 SI 指数向量，按 kg m s A K mol cd 排列，空格分隔七个整数 |
| findings.csv | id,claim,priority,location,evidence,impact,confidence,action,acceptance,status | 从报告提取问题，每行一项，保留原编号 |

从技能目录运行，替换 INPUT 和 OUT 为私有目录中的实际路径。

```sh
python3 scripts/audit.py INPUT OUT.csv
python3 scripts/audit.py INPUT OUT.xlsx
```

CSV 仅含检查结果，无第三方依赖。Excel 需要 openpyxl，包含 Findings 和 Checks 两张表。输出须用新文件名。核对行数及关键单元格。只给 findings.csv 时使用 Excel 方式。

默认离线，仅在允许外部查询、确认所有标识均为公开 DOI 后追加 `--crossref`，逐个向 Crossref 核对元数据。不可达、无记录或其他注册机构的 DOI 一律保持待核。编号对上不能证明论述得到支持，须继续读原始来源。离线时不能声称已验证文献。量纲一致无法证明推导正确，容差内一致也无法证明原始数据可靠。脚本不推导量纲、不生成复算值、不代替同行判断。
