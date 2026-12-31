# 图表指南

## 出图规范

图宽按模板实测；`make_figure.py` 按稿件的 `\documentclass` 自动选择下面的配置，记在 `figures/scripts/figure_style.json`，同一稿件的所有图共用：

| 配置 | 模板 | 单栏图宽（`figure`） | 通栏图宽 | 图中字号与字体 |
| --- | --- | --- | --- | --- |
| `ieee` | `ieee-conference`、`ieee-journal` | 252 pt（3.49 in，`\columnwidth`） | 516 pt（7.16 in，`figure*`） | 8 pt，Times New Roman |
| `lncs` | `springer-lncs` | 单栏 347 pt（122 mm，`\textwidth`） | 同左 | 9 pt，Times New Roman |
| `elsevier` | `elsevier` | 90 mm（255 pt），按原尺寸插入 | 390 pt（投稿稿 `\textwidth`） | 8 pt，Times New Roman |
| `article` | `generic-article`，以及认不出的英文模板 | 单栏 455 pt（160 mm） | 同左 | 9 pt，Times New Roman |
| `zh` | `chinese-journal` 及 ctex 中文模板 | 233 pt（82 mm） | 484 pt（170 mm，`figure*`） | 六号（7.5 pt）宋体，西文 Times |

- 按版面宽度直接出图，插入时不再缩放；所有图的字号、线宽和配色一致。
- 英文稿的图中文字全部为英文；中文稿的图中文字用中文，数字和单位符号用西文。坐标轴写物理量和括号内的单位，如 "Temperature (K)"、“温度（K）”，不写 "Temperature/K"，也不只写单位或符号。
- 图内不放标题，标题写进 caption；多子图用 (a)(b) 标注。
- 黑白打印也能区分各系列：颜色之外同时用标记、线型或填充纹理区分。
- 优先导出嵌入字体的矢量 PDF。位图分辨率：彩色和灰度图 300 dpi 以上，线条图 600 dpi 以上；出版社要求更高时从其规定。

用户提供的模板不在表中时：在模板里编译 `\typeout{\the\columnwidth, \the\textwidth}` 量出宽度，再运行 `make_figure.py ... --column-pt <单栏宽> --page-pt <通栏宽>`；也可以用 `--style` 指定上表中最接近的配置。

## 内置模板

| 模板 | 适合 |
| --- | --- |
| `line` | 收敛曲线、指标随参数或时间变化、灵敏度分析 |
| `bar` | 多种方法在多个场景、数据集上的对比 |
| `forecast` | 预测值与实测值、训练/测试划分、预测区间与残差 |
| `heatmap` | 相关矩阵、双参数网格、OD 或转移矩阵 |
| `box` | 随机算法多次独立运行的结果分布 |
| `pareto` | 双目标优化的 Pareto 前沿与折中解 |
| `gantt` | 调度方案甘特图 |

模板都按单栏宽度出图；需要通栏时把脚本顶部的 `WIDTH` 改为 `"page"`，同时调整 `new_figure()` 的 `aspect`，让图高合适。`make_figure.py` 把模板和共享样式 `conference_style.py` 复制到稿件的 `figures/scripts/`，运行后生成 `figures/<名称>.pdf` 和 600 dpi 的 PNG 预览：

1. 运行模板，先看演示效果。演示图带“DEMO DATA”水印。
2. 修改 `figures/scripts/<名称>.py` 的 `load_data()`，读取真实结果（原稿代码的输出或数据文件），按稿件语言写好坐标轴和图例，把 `DEMO = False`，再直接运行该脚本重新出图。
3. 不在模板里编造数据；没有数据支撑的新图不画，列入待办。原稿已有的图按下文“原稿图件”处理。
4. 插入正文（Elsevier 稿的单栏图去掉 `width=\columnwidth`，按原尺寸插入）：

```latex
\begin{figure}[t]
  \centering
  \includegraphics[width=\columnwidth]{figures/convergence.pdf}
  \caption{Best objective value of four algorithms over 200 iterations.}
  \label{fig:convergence}
\end{figure}
```

英文稿的 `save_figure()` 发现图中有中文时会停止，并且不写出文件；中文稿缺少宋体时会提示安装。

## 没有合适模板时

- **原稿已有绘图代码**：把代码放进 `figures/scripts/`，改用 `from conference_style import new_figure, save_figure` 建图和出图，英文稿的标注全部改为英文。
- **复杂统计或机器学习图**（SHAP、泰勒图、带置信区间的 ROC、空间格网等）：先在 `mathmodel-figure-templates` 的模板目录里找匹配项，复制后替换数据，再改为模板的版面宽度和稿件语言的标注，确认缩放后的最小字号不低于 7 pt。
- **方法框架图、流程图**：简单流程直接用 TikZ 写在 LaTeX 里，字体自动与正文一致；复杂示意图用 `4drawio` 画 draw.io，文字与稿件语言一致，导出 PDF。
- **估算印刷字号**：印刷字号 ≈ 图中字号 × 版面宽度 ÷ 画布宽度（两个宽度用同一单位）。例如 1360 px 宽的 draw.io 图放进 516 pt 的通栏，14 px 文字印刷后约 5.3 pt，需要缩小画布或加大字号。

## 原稿图件

原稿中支撑主线的关键图（方法示意、主要结果、验证或误差分析）都要进入新稿，按下面的方式重绘或保留。

- 有数据或代码：重绘，统一样式。
- 只有图片且图中有中文：不能直接放进英文稿（中文稿可以保留）。先向用户要数据或代码重绘；能从图中读出近似数据时，可以数字化后重绘，并在 caption 和改稿说明中注明为近似值；都做不到时列入投稿前待办，不交付含中文的图。
- 照片、实物图和软件截图：保留原图，图中的中文标注改为英文或裁掉。

## 检查

`check_manuscript.py` 会把 `DEMO = True` 报为错误，把绘图脚本中的中文字符串列为提示。编译后逐页查看 PDF：图中字号与正文协调，线条清晰，黑白打印可辨，没有裁切，也没有“DEMO DATA”水印。
