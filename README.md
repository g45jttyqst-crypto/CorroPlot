# CorroPlot

Compare electrochemical scans and transients from two-column instrument exports.
用两列数据叠加绘制极化曲线、恒电位和恒电流响应，支持 TIFF、PNG、SVG 和 PDF。

![Cathodic branches of two synthetic scans](examples/cathodic.png)

## Quick start · 快速开始

From the repository root, use Python 3.10 or newer in a virtual environment.
在仓库根目录执行以下命令，使用 Python 3.10 或更高版本。

```bash
python -m pip install .
corroplot cathodic examples/Synthetic-A.csv examples/Synthetic-B.csv -o cathodic.png
corroplot anodic examples/Synthetic-A.csv examples/Synthetic-B.csv -o anodic.tif --dpi 600
python -m unittest discover -s tests
```

## Data contract · 数据格式

| Mode 模式 | Column 1 第一列 | Column 2 第二列 |
| --- | --- | --- |
| anodic 阳极 | Signed current density 电流密度 (A/cm²), i > 0 | Potential 电位 (V) |
| cathodic 阴极 | Signed current density 电流密度 (A/cm²), i < 0 | Potential 电位 (V) |
| potentiostatic 恒电位 | Time 时间 (s) | Current density 电流密度 (A/cm²) |
| galvanostatic 恒电流 | Time 时间 (s) | Potential 电位 (V) |

Use comma-separated CSV or whitespace-separated text. Prefix comments and headers with
`#`. Each file supplies one curve. Use the filename stem as the sample name.
Supply current density already normalized by area. The default reference is SCE.
`--reference Ag/AgCl` changes only the axis label. The default resolution is 300 dpi.

CSV 用逗号分隔，TXT 用空格或制表符分隔。表头与注释行以 `#` 开头。每个文件对应一条曲线，文件名用作图例。
请先将电流按暴露面积换算为电流密度。参比电极默认为 SCE，修改标签时请自行完成电位换算。

Sweep plots show the selected branch on a logarithmic magnitude axis.
Zeros and the opposite sign leave gaps, preserving scan order. Time traces retain signed values.
极化曲线按电流符号选取分支，以绝对值绘制对数轴。零点和反号区间断开，保留采集顺序。时间曲线保留正负号。

## Python

```python
from pathlib import Path
from corroplot import plot_curves

figure = plot_curves(sorted(Path("examples").glob("*.csv")), "cathodic")
figure.savefig("comparison.pdf")
```

## Example data · 模拟数据

Both example scans are synthetic. For overpotential η from −0.2 to 0.2 V in
2 mV steps, E = E₀ + η and i = i₀ (10^(η/0.08) − 10^(−η/0.12)).
A uses (−0.52 V, 20 µA/cm²) and B uses (−0.47 V, 6 µA/cm²).
两组模拟数据仅用于演示绘图与验证分支筛选。
