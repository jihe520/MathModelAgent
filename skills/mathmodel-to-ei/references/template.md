# 模板说明

## 内置模板

每个模板是 `assets/template/<id>/` 下的一个目录：`template.json` 记录名称、说明和官方链接，供 `init_manuscript.py` 读取；`main.tex` 是本技能编写的稿件骨架，开头注释写明该模板的排版规则、引用格式、图宽、AI 使用声明位置、出处和核对日期；`references.bib` 只有一个占位条目。出版社的类文件和样式文件原样保留，不做任何修改，SHA-256 记在 `assets/academic-template-sha256.json`，`init_manuscript.py` 复制前会核对。

| id | 文档类 | 出版社文件（版本 / 许可） | 编译 | 官方出处 |
| --- | --- | --- | --- | --- |
| `ieee-conference` | `IEEEtran`（conference） | `IEEEtran.cls` V1.8b（取自 IEEE 会议模板包，CRLF 原样）、`IEEEtran.bst` 1.14（CTAN，比 IEEE 网站包里的 1.12 新）；LPPL 1.3 | pdfLaTeX + BibTeX | https://www.ieee.org/conferences/publishing/templates |
| `ieee-journal` | `IEEEtran`（journal） | 同上 | pdfLaTeX + BibTeX | https://template-selector.ieee.org/ |
| `springer-lncs` | `llncs`（runningheads） | `llncs.cls` v2.26（2025-02-25，CTAN 最新，CC BY 4.0，见 `README-llncs.md`）、`splncs04.bst`（LPPL） | pdfLaTeX + BibTeX | https://link.springer.com/series/558/information-for-authors-and-editors |
| `elsevier` | `elsarticle`（preprint, 12pt） | `elsarticle.cls` 3.4c（CTAN 的 3.5 只改了版权年份和联系邮箱）、`elsarticle-num.bst` 2.1；Elsevier，LPPL 1.3 | pdfLaTeX + BibTeX | https://www.elsevier.com/researcher/author/policies-and-guidelines/latex-instructions |
| `generic-article` | `article` | 无（只用标准宏包 geometry、newtx、natbib） | pdfLaTeX + BibTeX | — |
| `chinese-journal` | `ctexart`（twocolumn） | 无（`ctex` 与 `gbt7714` 宏包由 TeX Live / MiKTeX 提供，LPPL 1.3c） | XeLaTeX + BibTeX | GB/T 7713.2—2022、GB/T 7714—2025 |

`assets/ieee-conference-2019/` 保存 IEEE 会议模板原件（`conference_101719.tex/.pdf`、`IEEEtran_HOWTO.pdf`、`fig1.png`，2019 年快照，SHA-256 在 `assets/template-sha256.json`），只作对照，不复制进稿件。`fig1.png` 是示例图，不能作为研究结果。

这些文件是 2026-12 的快照，不代表已核验为某个期刊或会议的最新要求。投稿前以目标期刊或会议的作者须知为准；规则变化时更新对应模板的 `main.tex` 注释和核对日期，类文件换成出版社新版并同步更新 `academic-template-sha256.json`。

## 使用要点

- 不修改类文件、不改字号、栏宽和页边距来挤页数；需要的宏包少量添加在 `main.tex` 导言区。
- 作者匿名、纸张尺寸、版权行、页数上限等以目标期刊或会议要求为准。没有要求时使用模板默认设置，并在改稿说明中记录；不要凭空添加版权号、基金或 DOI。
- 文件预览不代表编译通过；使用当前环境可用的完整编译器，无法编译时明确告知，不伪造成功记录。

## 用户提供的模板

用户可以修改内置模板的副本，或提供期刊、会议、学校的模板（LaTeX 文件、Word 模板或 ZIP）。ZIP 先解压到单独的新目录，再按普通文件夹处理：

- 用 `init_manuscript.py --source <路径> --output <稿件目录>` 复制，不改动用户的原件；脚本不复制 `template.json`、隐藏目录和编译产物。
- 由内置模板修改而来的副本保留了 `main.tex` 开头的规则注释；其他模板没有这些注释，先读模板自带的说明、示例正文和出版社作者指南，再把排版、引用和 AI 声明要求记进改稿说明。
- 入口是 Word 文件时按 [Word 模板](word-templates.md) 处理。

## 未内置的出版社模板

以下出版社的模板没有授予再分发许可（Wiley 的类文件写明 All rights reserved，其余未声明许可），不随本技能分发，请用户从官网下载后提供文件路径。转换时按模板自带的说明和下面的 AI 使用政策处理（2026-12-09 核对，以出版社当前政策为准）：

| 出版社 | 官方模板与作者指南 | AI 使用声明 |
| --- | --- | --- |
| Springer Nature 期刊 | https://www.springernature.com/gp/authors/campaigns/latex-author-support | 按风险分级：AI 不能署名；用 LLM 润色语言允许并鼓励披露；大量改写或写作支持必须披露；未指定位置（政策页 https://link.springer.com/brands/springer/journal-policies ） |
| Wiley | https://authors.wiley.com/author-resources/Journal-Authors/Prepare/latex-template.html | 起草、编辑、翻译写在致谢；方法、数据、文献综述类写在方法部分；生成或修改的图片写在图注；简单语法修改通常不用披露（https://www.wiley.com/publishing/article/ai-guidelines ） |
| MDPI | https://www.mdpi.com/authors/latex | 投稿信中说明；方法部分写明具体用法；致谢写一段含工具版本和提示词的声明；文字编辑类用途不用声明；AI 不能署名（https://www.mdpi.com/ethics ） |
| Taylor & Francis | https://authorservices.taylorandfrancis.com/publishing-your-research/writing-your-paper/formatting-and-templates/ （各刊模板以期刊投稿须知为准） | 写明工具全名与版本、用法和原因；未指定位置；AI 不能署名（https://taylorandfrancis.com/our-policies/ai-policy/ ） |

内置模板对应的政策：IEEE 写在致谢（Acknowledgment）；Elsevier 在参考文献前单列声明；Springer LNCS 按上面 Springer Nature 的分级，模板放在 credits 的致谢里；通用英文稿按 COPE，写在方法或类似部分；中文期刊按《学术出版中 AIGC 使用边界指南 4.0》（2026-11，https://www.istic.ac.cn/html/1/227/243/245/3319389011171817344.html ），可放在方法、注释、致谢或附件，写明使用者、工具及版本号、使用日期、提示词、生成或参与生成的部分。
