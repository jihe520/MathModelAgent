# 英文写作指南

目标是让读者读到一篇用英文写成的期刊或会议论文，而不是中文论文的译文。数值、公式、符号和实验设置与原稿严格一致；句子、段落和措辞按英文论文的习惯重新组织。

## 写作流程

1. **先定术语。** 在 `改稿说明.md` 建术语表：中文术语、英文术语、依据。英文术语以同领域英文文献的通行叫法为准，拿不准时用 `paper-search` 检索同方法、同问题的英文论文，或核对所引文献原文；不按字面逐字拼。同一概念全文只用一个译名，缩写在摘要和正文首次出现时都写全称。
2. **先写英文要点，再成文。** 每节先用英文列出要点：论点、对应证据（原稿页码、表、文件）、引用和图表，按论文的论证顺序排列，再依据要点直接写英文段落。原稿只用来核对数字、公式、变量定义和实验设置，不逐句对照翻译，不沿用中文的段落顺序和句子边界。
3. **按章节惯例写。**
   - Title：名词短语，写清问题和方法，不用 "Research on ..." "Study on ..."；
   - Abstract：一段话，依次写问题、方法、实验范围、关键定量结果和结论，不写论文结构；长度按模板注释和目标期刊/会议的要求；
   - Introduction：背景只写到引出具体问题为止，不从“随着……的发展”写起；结尾逐条列出贡献，每条都能在后文找到证据；
   - 方法与实验：用 "we" 或研究对象作主语，优先主动语态；描述方法用一般现在时，描述已完成的实验用一般过去时；
   - 结果：先给结论，再给数字和比较对象，例如 "The proposed method reduces the total cost by X% compared with GA (Table II)."，不写“效果良好”“具有一定参考价值”；
   - Conclusion：总结发现、局限和后续工作，不重复摘要，不喊口号。
4. **通读修改英文稿。** 初稿完成后只读英文，从读者角度逐节通读，不对照中文原文。重点改：
   - 一句话塞进多个意思、用逗号串起多个分句——拆成一句一事；
   - 中文语序：主语前堆长修饰语，"By ..., through ..., we ..." 叠加状语；
   - 无主句和成串的 "It is ... that ..."；
   - 冠词、单复数、时态和术语前后不一致；
   - 没有证据支撑的程度词与判断：very、greatly、effectively、fully、obviously。
5. **运行检查脚本。** 交付前运行 `scripts/check_manuscript.py`（见 SKILL.md 第 6 步）。错误必须修完；提示逐条改写，确实恰当的保留，并在 `validation/` 写明理由。脚本只能发现常见句式，不能代替第 4 步的通读。

## 常见直译与改写

| 中文原稿 | 直译（避免） | 英文论文写法 |
| --- | --- | --- |
| 为了解决问题一，本文建立了……模型 | In order to solve Problem 1, this paper establishes a ... model | We develop a ... model for ... |
| 由图 3 可知…… | It can be seen from Fig. 3 that ... | Fig. 3 shows that ... |
| 结果表明模型效果良好 | The results show that the model has a good effect. | 写出指标、数值和比较对象 |
| 具有一定的参考价值 | has certain reference value | 写清结果能用在哪里，或删除 |
| 随着经济的快速发展 | With the rapid development of the economy | 直接从具体问题写起 |
| 越来越多 | more and more | increasingly / a growing number of |
| 首先……其次……最后 | Firstly, ... Secondly, ... | First, ... 或按段落主题句组织 |
| 根据题目要求 / 附件 2 | according to the requirements of the title / Attachment 2 | 说明研究问题和数据来源 |
| 综上所述 | To sum up / In a word | 删除，直接写结论 |
| 温度/K（坐标轴） | Temperature/K | Temperature (K) |

## 引用与编号的写法

以所选模板入口文件开头注释中的约定为准。IEEE 模板（`ieee-conference`、`ieee-journal`）的写法，转换时照做，`check_manuscript.py` 会按这些写法给出提示：

- 图写作 "Fig. 1"，句首也用缩写；
- 公式直接写 "(1)"，不写 "Eq. (1)" 或 "equation (1)"，只有句首写 "Equation (1) is ..."；
- 文献直接写 "[3]"，不写 "Ref. [3]"，只有句首写 "Reference [3] ..."。

其他模板按出版社的习惯：Springer LNCS 的示例论文写 "Fig. 1"、"Table 1"；Elsevier 期刊以各刊 Guide for Authors 为准。各模板通用：小数点前补零（0.25）；单位不混用全称和符号；"et al." 中 "et" 后不加句点。

竞赛特有的内容不进入投稿稿：问题重述、“问题一/二/三”编号、“本题”“附件”“题目要求”等说法，以及集中罗列的假设和符号表；它们按 [改写与核验指南](conversion-guide.md) 并入研究问题、数据说明和模型章节。
