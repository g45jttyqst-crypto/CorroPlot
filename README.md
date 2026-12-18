# CorroPlot · 电化学曲线绘图工具

**把两组实验数据放到同一张图上，比较它们在相同电位下的电流响应。**

CorroPlot 面向做腐蚀与电化学实验的研究者。把仪器导出的数据整理成两列，选择曲线类型，程序就会筛选相应的数据、标注坐标和图例，导出可用于报告或论文的图片。

*CorroPlot overlays electrochemical curves from two-column CSV or text files. Export PNG, TIFF, PDF or SVG from the command line or Python.*

## 两个样品在相同电位下，电流相差多少？

下图来自仓库中的两组模拟数据 [A](examples/Synthetic-A.csv) 和 [B](examples/Synthetic-B.csv)。每组数据都包含正、负电流。选择阴极模式后，程序取出负电流部分，用绝对值绘制对数横轴。

![模拟样品 A 和 B 的阴极极化曲线。横轴是电流密度绝对值，纵轴是相对于饱和甘汞电极的电位。](examples/cathodic.png)

**怎样读这张图？** 在纵轴找到 −0.60 V，沿水平方向找到与两条曲线相交的两个点。蓝线 A 约为 90.8 µA/cm²，橙线 B 约为 72.5 µA/cm²。这个电位下，A 的阴极电流密度绝对值约为 B 的 1.25 倍。两条曲线在其他电位有交叉，比较时要写明所选电位。

## 复现这张图

下载并解压仓库，在含有 `pyproject.toml` 的文件夹中打开终端。下面以 macOS 或 Linux、Python 3.10 及以上版本为例。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
corroplot cathodic examples/Synthetic-A.csv examples/Synthetic-B.csv -o cathodic.png
```

打开当前文件夹里的 `cathodic.png` 即可查看结果。把模式改成 `anodic`，可以从同一对文件导出 600 dpi 的阳极曲线图。

```bash
corroplot anodic examples/Synthetic-A.csv examples/Synthetic-B.csv -o anodic.tif --dpi 600
```

*From the repository root, use Python 3.10 or newer. The first command sequence creates a virtual environment, installs the package and recreates the figure above. The second exports the anodic branches.*

## 换成自己的数据

每个文件对应一条曲线，文件名用作图例。将命令里的两个示例路径换成自己的文件路径即可。根据实验类型，按下表排列两列数据。

| Mode 模式 | Column 1 第一列 | Column 2 第二列 |
| --- | --- | --- |
| anodic 阳极 | Signed current density 电流密度 (A/cm²), i > 0 | Potential 电位 (V) |
| cathodic 阴极 | Signed current density 电流密度 (A/cm²), i < 0 | Potential 电位 (V) |
| potentiostatic 恒电位 | Time 时间 (s) | Current density 电流密度 (A/cm²) |
| galvanostatic 恒电流 | Time 时间 (s) | Potential 电位 (V) |

例如，模拟样品 A 的 CSV 文件开头如下。第一列是带正负号的电流密度，第二列是电位。

```csv
# Synthetic current density (A/cm2), potential (V vs. SCE)
-0.000928254521,-0.72
-0.000893300191,-0.718
-0.000859661507,-0.716
```

- **文件格式**　CSV 用逗号分隔，TXT 用空格或制表符分隔。表头和注释行以 `#` 开头。所选分支至少要有两个有效点。
- **电流单位**　如果仪器给出的是电流，请先除以电极暴露面积。例如 2 cm² 电极测得 −0.2 mA，第一列应填 −0.0001 A/cm²。
- **参比电极**　默认使用饱和甘汞电极（SCE）标签。`--reference Ag/AgCl` 只改变标签，电位换算由使用者完成。
- **曲线处理**　极化曲线按电流正负选取分支，零点和反号区间断开，保留采集顺序。时间曲线保留正负号。图片默认分辨率为 300 dpi。

Use comma-separated CSV or whitespace-separated text. Prefix comments and headers with
`#`. Each file supplies one curve. Use the filename stem as the sample name.
Supply current density already normalized by area. The default reference is SCE.
`--reference Ag/AgCl` changes only the axis label. The default resolution is 300 dpi.

Sweep plots show the selected branch on a logarithmic magnitude axis.
Zeros and the opposite sign leave gaps, preserving scan order. Time traces retain signed values.

## Python 调用与测试

```python
from pathlib import Path
from corroplot import plot_curves

figure = plot_curves(sorted(Path("examples").glob("*.csv")), "cathodic")
figure.savefig("comparison.pdf")
```

在安装后的环境中运行测试，检查极化分支、时间曲线坐标和异常输入处理。

```bash
python -m unittest discover -s tests
```

## Example data · 模拟数据

Both example scans are synthetic. For overpotential η from −0.2 to 0.2 V in
2 mV steps, E = E₀ + η and i = i₀ (10^(η/0.08) − 10^(−η/0.12)).
A uses (−0.52 V, 20 µA/cm²) and B uses (−0.47 V, 6 µA/cm²).
两组模拟数据仅用于演示绘图与验证分支筛选。
