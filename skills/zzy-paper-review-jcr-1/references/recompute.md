# 从人工确认的数值独立复算

[recompute.py](../scripts/recompute.py) 使用 Python 3.9+ 标准库，在本地计算描述性指标。先核定单位、观察对象、排除规则和原始行对应关系。只据汇总数计算时，标明“由汇总数复算”。单凭数值相符无法验证样本独立性、因果关系或数据真实性。

在技能目录运行，PRIVATE 指向已有的私有目录，run01 和 checks.csv 须为新路径。

```sh
python3 scripts/recompute.py PRIVATE/input.csv PRIVATE/run01
python3 scripts/audit.py PRIVATE/run01 PRIVATE/checks.csv
```

## 输入示例

下面的虚构数据展示同一个变化的两种口径，以及两组配对误差的均方根。

```csv
result,location,metric,input_unit,unit,reported,tolerance,n,record,x,y
A,Abstract,relative_pct,%,%,10,0.05,1,Table2,80,90
B,Table2,pp_change,fraction,pp,10,0.05,1,Table2,0.80,0.90
C,Fig3,rmse,mm,mm,2.236,0.0005,2,S01,2,1
C,Fig3,rmse,mm,mm,2.236,0.0005,2,S02,4,7
```

A 应为相对增加 12.5%，超出容差。B 为增加 10 个百分点。用判对数代替准确率计算相对增幅时，须先证明两组分母相同且有效；分母不同应先分别计算比例。C 为 √5 mm，保留三位小数后与报告吻合。

- UTF-8 CSV，表头与示例一致。result 为字母或数字开头的英文编号，可含点、连字符、下划线。每组前八列逐字一致。location 为稿内定位，record 为组内唯一的源记录定位。保留输入及其对应的原始来源。
- n 是本组预期输入行数。比例和变化每组仅一对，填 1。不要用行数推断独立样本数。重复测量、遗漏整组、换编号的重复值或错误配对仍需人工核对。
- reported 为文中数值，tolerance 是事先确定的非负绝对容差，均按 unit 计。数值不带单位或百分号，至多 20 位有效数字，科学记数的调整指数限 −50 到 50。按原始精度复算，原始数值仅有舍入值时另行考虑误差传播。
- x、y 共用 input_unit。只核查标签一致性，不能检测实际单位填错或自动换算。没有默认缺失值、权重或分组聚合。以下约定不匹配时不要强套。

| metric | x 和 y | input_unit → unit | 算法 |
|---|---|---|---|
| mean | x 观测值，y 留空 | 同一单位 | 算术平均 |
| sample_sd | x 观测值，y 留空 | 同一单位 | 离均差平方和除以 n−1 后开方，n≥2 |
| mae | x 真值，y 预测值 | 同一单位 | 绝对误差平均 |
| rmse | x 真值，y 预测值 | 同一单位 | 平方误差平均后开方 |
| accuracy_pct | x 真值，y 预测值，均为无前导零的非负整数类别码 | class → % | 相等行数除以总行数再乘 100 |
| proportion | x 成功数，y 总数 | count → fraction | x/y，整数且 0≤x≤y、y>0 |
| pp_change | x 基线，y 新值，各在 0 到 1 | fraction → pp | 100 × (y−x) |
| relative_pct | x 正基线，y 新值 | 同一输入单位 → % | 100 × (y−x)/x，下降为负值 |

## 结果与限制

查看 run01/calculations.json 中输入文件 SHA-256、源行号、公式、单位、绝对差、容差判断与常量警告。numbers.csv 可直接交给核查工具。复算结果最多保留 40 位有效数字，绝对差等于容差时算作符合。若舍入改变判定，转人工核查。

输入不合法时整批停止。结果超差或某列为常量会保留结果并提示，进程成功仅代表计算完成。常量可能有科学意义，不能据此断定错误。输出目录在支持的系统上以 0700 模式创建，使用前仍需确认访问权限。
