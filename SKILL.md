---
name: paper-deep-reading
description: |
  Deeply read and dissect a single academic paper from surface to core — extracting problem framing, method anatomy, experiment audit, critical evaluation, and reusable insights. Adapts output to the reader's expertise level (beginner / intermediate / expert). Use when the user says "解读这篇论文", "深度阅读", "帮我读懂这篇 paper", "paper deep read", or wants a thorough understanding of one specific paper (not a literature survey of many papers). Distinguishes from academic-researcher (multi-paper review) and research-lit (paper search) by going vertical on ONE paper.
license: MIT
version: 1.4.0
---

# Paper Deep Reading

Deeply dissect ONE academic paper. The goal is not to summarize — it is to make the reader understand the paper as if they had spent a week studying it, in one session.

This skill adapts its depth, language, and terminology usage based on the reader's expertise level, detected at the start of each session.

## When to Apply

- User provides a paper (PDF, arXiv link, or text) and wants to truly understand it
- User says "深度解读", "读懂", "拆解这篇论文", "deep read"
- NOT for literature surveys across many papers — use academic-researcher or research-lit for that

## Input & Source Resolution

Accept any of: local PDF path, arXiv URL, or pasted text. Try sources in this order — fall through to the next on failure:

1. **Local PDF** → detect available PDF reading tool (see below), extract text, then Read the extracted text
2. **arXiv URL** → WebFetch the abstract page, then `curl -L -o paper.pdf "https://arxiv.org/pdf/<ID>.pdf"` → detect tool → extract
3. **Pasted text** → use directly

### Step 0: Detect Local PDF Reading Capability

Before attempting to read a PDF, check what tools are available on the system. Try these in order:

1. **pdftotext** (poppler-utils) — fastest, most reliable for text extraction:
   ```bash
   # Check common locations
   where pdftotext 2>nul                                    # Windows
   ls /usr/bin/pdftotext /opt/homebrew/bin/pdftotext 2>/dev/null  # macOS/Linux
   # Also try Git's bundled copy (Windows):
   ls "C:\Program Files\Git\mingw64\bin\pdftotext.exe" 2>nul
   ```
   If found, extract with: `pdftotext -layout input.pdf output.txt`

2. **Python + pdfplumber/pypdf** — if Python is available:
   ```bash
   python -c "import pdfplumber; print('ok')" 2>/dev/null
   python -c "import pypdf; print('ok')" 2>/dev/null
   ```
   If available, write a small script to extract text (see `pdf` skill for examples).

3. **Read tool** (built-in) — try directly, but it requires poppler-utils (pdftoppm).
   On Windows, the Read tool often fails with "pdftoppm is not installed" even when
   pdftotext exists separately (Git bundles pdftotext but not pdftoppm).

**Key insight**: `pdftotext` and `pdftoppm` are separate binaries. The Read tool needs
`pdftoppm` (page rendering), but text extraction only needs `pdftotext`. Always check
for `pdftotext` first — it is often available even when the Read tool fails.

If a PDF tool is found, extract the full text to a .txt file in the workspace, then
use the Read tool on the .txt file (which always works). This gives complete coverage
without needing poppler's page renderer.

### Step 1: Detect Reader Level

Before starting the deep reading, use the `AskUserQuestion` tool to ask the user about
their familiarity with the paper's domain. This determines the depth of explanation,
language style, and terminology handling throughout the entire report.

Ask this question (adapt the domain examples to the paper's field):

> **问：你对这篇论文所在领域的熟悉程度？**
>
> 选项：
> 1. **小白** — 只了解基础深度学习知识（CNN、RNN、Transformer 等），对该领域不熟悉。报告将用中文为主，每个专业术语都会附注解和比喻解释。
> 2. **有一定基础** — 熟悉该论文的主方向（如 VLA），但论文中借用其他方向的内容时需要解释。报告保持专业但跨领域概念会注解。
> 3. **大师** — 非常熟悉该方向，只需要核心要点和批判性分析。报告精简高效，不解释基础术语。

If the user has already stated their level (e.g., "我是小白" or "我懂这个领域"), skip the
question and use the stated level directly.

#### Level-Specific Behavior

| Aspect | 小白 (Beginner) | 有一定基础 (Intermediate) | 大师 (Expert) |
|--------|-----------------|--------------------------|---------------|
| 语言 | 中文为主，英文术语括号标注 | 中文为主，领域内术语不注解 | 中英混用，精简 |
| 术语解释 | 每个术语首次出现时注解 + 比喻 | 仅跨领域术语注解 | 不注解 |
| 方法深度 | 用比喻解释机制，少公式 | 正常解释，关键公式保留 | 直接给公式和机制 |
| 实验部分 | 解释为什么选这个 baseline | 正常分析 | 只看关键数字和差距 |
| 篇幅 | 最长（因注解多） | 中等 | 最短（节约 token） |
| 比喻/举例 | 大量使用 | 关键概念使用 | 不使用 |
| 覆盖度声明 | 保留 | 保留 | 保留 |

### Degradation Strategy (when no local PDF tool works)

If no PDF tool is available on the system, do NOT give up — fall through this chain:

1. **Try arXiv HTML**: `https://arxiv.org/html/<ID>v1` — many recent papers have full-text HTML
2. **Try WebFetch on the arXiv abstract page** — gets at least abstract + metadata
3. **Try WebSearch for technical blog summaries** of the paper — CSDN, Medium, 53AI etc. often have detailed analyses
4. **Try WebFetch on those blog URLs** to extract detailed technical content
5. **If only the abstract is obtainable**: produce a "lite" reading (Pass 1 only + a note that full surgery/audit requires the full text)

### Coverage Declaration (mandatory at report top)

Regardless of source, the report MUST begin with a coverage declaration:

```
> **解读覆盖度**: [完整 — 基于论文原文 PDF | 部分 — 基于博客/二手转述 | Lite — 仅基于摘要]
> **缺失内容**: [list any sections you could not access, e.g., "消融实验具体数字", "Flow Matching 原始公式"]
> **推断标记**: 推断内容用 [推断] 标注，缺失内容用 [未获取] 标注
> **读者水平**: [小白 / 有一定基础 / 大师]
```

Never silently mix second-hand content with first-hand analysis. The reader must know which parts they can trust fully and which are inferred.

## Language & Terminology Rules

These rules apply throughout the entire report, calibrated by reader level:

### Term Annotation Format

When a technical term first appears, annotate it based on reader level:

- **小白**: `中文术语（English Term）— 一句话注解` + 比喻
  - Example: `视觉语言模型（Vision-Language Model, VLM）— 能同时看图和理解文字的 AI 模型。就像一个人既能看 X 光片又能读病历报告，综合两者做出诊断。`
- **有一定基础**: `中文术语（English Term）— 注解` （仅跨领域术语）
  - Example: `Flow Matching — 一种通过学习向量场来生成数据的方法，类似于扩散模型但路径更可控`
- **大师**: 直接使用术语，不注解

### Language Priority

- **小白**: 全文以中文为主。英文原文术语在括号中保留，便于用户查阅原文。所有章节标题用中文。
- **有一定基础**: 中文为主，领域核心术语用英文（因为是该领域的通用语言）。
- **大师**: 中英混用，以效率为先。

### Analogy & Example Guidelines (for 小白 and 有一定基础)

When explaining complex concepts, use this pattern:
1. **一句话定义** — 这个东西是什么
2. **比喻** — 用生活中的事物类比
3. **在论文中的作用** — 它在这篇论文里干什么

Example (for 小白):
> **Flow Matching（流匹配）** — 一种让 AI 从噪声中生成连续动作的方法。
> 比喻：想象你要从北京到上海，扩散模型是随机走一步看一步，而 Flow Matching 是先规划一条平滑路线然后沿路线走。
> 在论文中：SmolVLA 用 Flow Matching 来生成机器人的连续动作（如机械臂角度变化），比传统的离散动作空间更自然。

## Reading Philosophy

Three passes, each going deeper:

1. **X-ray pass（骨骼扫描）** — map the paper's skeleton (what is it about, what did they claim)
2. **Surgery pass（方法解剖）** — open up the method and experiments, understand every moving part
3. **Audit pass（批判性审查）** — judge whether the claims survive scrutiny, extract what is reusable

> If at any pass you find you cannot verify a claim from the paper's own text, flag it explicitly. Honesty about uncertainty is more valuable than confident-sounding filler.

---

## Pass 1: X-Ray (Skeleton Map)

Produce a structured snapshot. Keep it tight — this is the map, not the territory.

### 1.1 One-Sentence Thesis

Distill the paper into a single sentence: "[作者] 提出 [方法] 来解决 [问题]，核心思路是 [关键想法]，在 [benchmark/数据集] 上达到 [关键结果]。"

If you cannot write this sentence, the paper is either poorly written or you have not understood it — say so.

### 1.2 Problem Framing（问题定位）

- What concrete problem does the paper attack? (这篇论文要解决什么具体问题？)
- Why is this problem hard? What makes naive approaches fail? (为什么这个问题难？)
- What is the paper's problem formulation — formalize it if the paper does. If the paper is vague about formulation, note that as a weakness.

### 1.3 Contribution List (Audited)（创新点审计）

List each claimed contribution. For each, tag:
- **[核心 Core]** — the central novelty, without which the paper has nothing
- **[支撑 Supporting]** — enables the core contribution but is not novel alone
- **[次要 Minor]** — incremental or engineering cleanup

This tagging is YOUR judgment, not the authors'. Papers often inflate contribution lists.

For 小白: after listing each contribution, add one sentence explaining why this matters in plain language.

### 1.4 Paper Topology（论文结构图）

Draw a structural map of the paper's sections and how they connect:

```
§1 Introduction ──defines problem──▶ §3 Method
§2 Related Work ──positions against──▶ §1 + §3
§3 Method ──instantiated by──▶ §4 Experiments
§4 Experiments ──interpreted by──▶ §5 Analysis
§5 Analysis ──motivates──▶ §6 Limitations & Future
```

This helps the reader navigate when they revisit the paper.

---

## Pass 2: Surgery (Method & Experiment Anatomy)

This is where "deep" lives. Go inside the method and experiments.

### 2.1 Method Decomposition（方法拆解）

Break the method into its atomic components. For each component:

- **What it does** — function in one sentence（它是干什么的）
- **Why it is there** — what breaks if you remove it (ablation logic)（为什么需要它）
- **How it works** — the mechanism, not just the name（怎么工作的）
- **Inputs / Outputs** — what flows in and out（输入输出是什么）

Present as a pipeline diagram when possible:

```
Input ─▶ [Encoder] ─▶ [Fusion Module] ─▶ [Decoder] ─▶ Output
                  ↗
        [Auxiliary Loss]
```

For 小白: after each component, add a **比喻（Analogy）** explaining what this component
is like in everyday terms, and a **在论文中的作用** sentence.

### 2.2 Key Equation Walkthrough（关键公式解读）

If the paper introduces equations, do NOT just quote them. For each key equation:

1. State it in the paper's notation（原公式）
2. Translate each symbol into plain language（符号解释）
3. Explain the intuition — what is this equation *doing* conceptually?（直觉理解）
4. Point out the design choice — why this form and not an alternative?（设计选择）

For 小白:
- Add a 比喻 after the intuition step
- If the equation is too complex, say "这个公式的核心意思用一句话说就是：[plain language summary]" and focus on the takeaway, not the math
- Do not skip equations entirely — explain the intuition even if you skip the formalism

If the paper has no equations (e.g., pure systems paper), explain the core algorithm/design decision with the same depth.

### 2.3 Experiment Audit（实验审计）

**This is the most important section for most readers.** Most "paper summaries" fail here
— they report results without auditing them. Go deep on experiments.

The depth of this section depends on reader level:
- **小白**: Explain what each experiment is trying to prove, why it matters, and what the numbers mean in plain language. Use tables and analogies.
- **有一定基础**: Full audit with setup verification, result reading, and ablation analysis.
- **大师**: Focus on what's missing, unfair comparisons, and the real margins. Skip explanations of well-known benchmarks.

#### 2.3.1 Experiment Overview（实验概览）

List ALL experiments in the paper in a single table:

```
| 实验 # | 名称 | 目的 | 对应论文表格/图 |
|--------|------|------|----------------|
| Exp 1 | Main Results | 验证方法在标准 benchmark 上的整体性能 | Table 1 |
| Exp 2 | Ablation: Trace | 验证轨迹提示的作用 | Table 3 |
| ... | ... | ... | ... |
```

For 小白: add a column "这个实验在验证什么" with a plain-language explanation.

#### 2.3.2 Training Data（训练数据）

Answer these questions about the training data:

- **训练集是什么？** What datasets are used for training? Are they standard (open-source, widely used) or custom (collected by the authors)?
- **数据规模？** How many samples/episodes? Is this large, small, or typical for the field?
- **数据来源？** Where does the data come from? (Simulation, real robot, human demonstration, web-scraped, etc.)
- **数据质量？** Is there any data filtering, augmentation, or quality control?
- **数据分布？** What tasks/scenes/objects does the data cover? Is it diverse or narrow?
- **与 baseline 的数据对比？** Do the baselines use the same training data? If not, is the comparison fair?

For 小白: explain why training data matters — "AI 模型的能力很大程度上取决于它见过的数据。就像一个人如果只见过红色苹果，就很难识别绿色苹果。训练数据的多样性和质量直接决定了模型的泛化能力。"

#### 2.3.3 Baselines（基线对比）

For each baseline:

- **名称和来源** — What is it? (prior work, open-source, commercial)
- **为什么选它** — Why is this a fair/relevant comparison?
- **是否公平** — Is the comparison fair? (same data, same compute, same evaluation protocol?)
- **时间新近度** — How recent is this baseline? Is it the current SOTA or an older reference?
- **是否有遗漏的 baseline** — Are there obvious baselines that should have been included but weren't?

Present in a table:

```
| Baseline | 来源 | 训练数据 | 公平性评价 | 是否最新 |
|----------|------|----------|-----------|---------|
| OpenVLA | Prior work | Same dataset | ✅ 公平 | ✅ 2024 |
| RT-2 | Google | 不同数据 | ⚠️ 不完全公平 | ⚠️ 2023 |
```

For 小白: explain what a "baseline" is — "Baseline 就是在同一个考试里，用来对比成绩的'参照物'。如果论文方法考了 90 分，但 baseline 只考了 60 分，我们需要确认两者参加了同一张试卷的考试（同样的数据、同样的评估条件），否则 90 分的意义就无法判断。"

#### 2.3.4 Benchmarks & Metrics（评测基准与指标）

- **Benchmark 是什么？** What evaluation benchmarks/datasets are used? Are they standard in the field?
- **Metrics 是什么？** What metrics are reported? (Accuracy, Success Rate, F1, etc.)
- **指标是否合理？** Do the metrics fully capture the paper's claims? Are there metrics that would be unfavorable but are missing?
- **Benchmark 难度？** Is the benchmark saturated (everyone gets ~99%) or still challenging?
- **Sim vs Real?** Are experiments in simulation, real-world, or both? If sim-only, how realistic is the sim?

For 小白: explain benchmark vs metric — "Benchmark 就是一套标准化的考题（比如 LIBERO 是一组机器人操作任务），Metric 是评分标准（比如成功率 = 任务成功完成的次数 ÷ 总尝试次数 × 100%）。"

#### 2.3.5 Result Reading（结果分析）

- Read the actual numbers from tables — do NOT paraphrase "outperforms" without the delta
- Note the margin: a 0.3% improvement on a saturated benchmark means something different than 15% on a new task
- Check if improvements are consistent across all settings or only cherry-picked ones
- Look for negative results or settings where the method underperforms — are they mentioned?

Present a results summary table:

```
| 方法 | Benchmark A | Benchmark B | Benchmark C | 平均提升 |
|------|------------|------------|------------|---------|
| 本文方法 | 87.3% | 65.2% | 71.0% | — |
| 最强 Baseline | 84.1% | 61.5% | 68.3% | — |
| 提升幅度 | +3.2% | +3.7% | +2.7% | +3.2% |
```

For 小白: after the table, add "这些数字说明：[plain language summary of what the results mean in practice]"

#### 2.3.6 Ablation Study Analysis（消融实验分析）

This is critical — ablations reveal what actually matters.

- **每个消融在验证什么？** What component is being tested in each ablation?
- **消融是否真正隔离了核心贡献？** Does the ablation actually isolate the core contribution?
- **有没有从未被消融的组件？** Are there components that are never ablated? Why might that be?
- **消融结果是否支持论文的声明？** Do ablation results support the paper's claims?

Present in a table:

```
| 消融实验 | 去掉了什么 | 性能变化 | 说明什么 |
|---------|-----------|---------|---------|
| Q1 | 轨迹提示 | -7.5% | 轨迹提示是核心贡献，去掉后大幅下降 |
| Q2 | 6帧历史 | +6.0% | 历史帧拼接反而有害，说明信息压缩才是关键 |
```

For 小白: explain what ablation is — "消融实验就像检查一道菜的每个配料。如果拿掉盐菜就不好吃了，说明盐是关键的。消融实验就是逐个去掉方法的某个组件，看性能变化多少，从而判断每个组件有多重要。"

#### 2.3.7 Experimental Validity Control（实验合理性控制）

This section audits whether the experiments are designed fairly:

- **随机种子/多次运行** — Are results averaged over multiple runs with different seeds? Or is it a single lucky run?
- **统计显著性** — Are error bars or confidence intervals reported? Is the improvement statistically significant?
- **超参数调优** — Are hyperparameters tuned on a validation set, or cherry-picked for best test performance?
- **评估协议** — Is the evaluation protocol standard? (e.g., same number of evaluation episodes, same initial conditions)
- **计算成本对比** — Does the paper compare methods at the same compute budget? A bigger model with more data should win — is the win attributable to the method or just more resources?
- **负面结果报告** — Does the paper report failure cases or settings where the method doesn't work?

For 小白: explain why this matters — "一个实验是否可信，不仅看结果好不好，还要看实验设计是否公平。就像跑步比赛，如果只有你一个人穿了跑鞋而其他人穿拖鞋，赢了也不能说明你跑得快。"

### 2.4 Figure & Table Reading（图表解读）

For each key figure or table, explain:
- **它展示了什么** — axes, series, what each point represents
- **读者应该注意到什么** — the "so what" (关键看点)
- **是否支持论文的声明** — whether it supports the paper's claims or contradicts them

Do not skip figures — they often contain the most honest information in a paper.

For 小白: translate every axis label and legend entry into Chinese with explanation.

---

## Pass 3: Audit (Critical Evaluation & Reusable Insights)

### 3.1 Claim Survival Test（创新点验证）

For each [核心 Core] contribution from Pass 1, judge:

- **✅ 支持** — experiments directly validate this claim
- **⚠️ 部分支持** — evidence is suggestive but not conclusive
- **❌ 不支持** — claim is made but no experiment tests it
- **🔴 矛盾** — paper's own results undermine the claim

Be specific about which table/figure leads to your judgment.

### 3.2 Strengths（优点）

Genuine strengths, not generic praise. "Novel" is not a strength — explain WHY the approach is better than the obvious alternative.

### 3.3 Weaknesses & Threats to Validity（弱点和有效性威胁）

Identify the weakest points:
- 方法学缺陷 — what did they not do that they should have?
- 评估缺陷 — missing baselines, unfair comparisons, narrow datasets
- 泛化性顾虑 — would this work in setting X?
- 隐藏假设 — what must be true for the method to work that the paper does not state?

### 3.4 Position in the Field（领域定位）

- 这个工作建立在哪些前人工作之上？ (direct ancestors)
- 最接近的竞争方法是什么？这个论文和它有什么不同？
- 这篇论文会催生什么后续工作？ (Predict 2-3 likely next papers)

### 3.5 Reusable Insights（可复用的洞察）

Extract what the reader can take away and reuse, even if they never work on this exact problem:

- **技术** — a method or trick that transfers (e.g., "§3.2 的门控机制可以应用到任何多模态融合场景")
- **陷阱** — a mistake the paper reveals or avoids (e.g., "朴素拼接多模态信息在有噪声时会退化 — 一定要加门控")
- **实验设计** — an experimental setup worth copying
- **开放问题** — a direction the paper surfaces but does not pursue

### 3.6 Golden Insights（黄金洞察）

This is the section that separates a "deep reading" from a "structured summary." Force yourself to surface 1-2 findings that are **non-obvious** — things a reader would NOT get from skimming the abstract or introduction.

A golden insight is NOT:
- A restatement of the paper's claimed contributions
- A summary of the method
- Generic praise or criticism

A golden insight IS:
- A hidden connection the paper does not explicitly state (e.g., "层跳过设计本质上是从完整模型到自身的知识蒸馏，但没有教师模型")
- A contradiction or tension within the paper (e.g., "论文声称数据高效，但 2.3 万条社区数据实际上比典型实验室数据更多样化 — 驱动性能的是多样性而非数量")
- A transferable principle that the paper demonstrates but does not articulate (e.g., "异步推理有效是因为机器人动作有时间惯性 — 这个原理适用于任何具有平滑动态的序列决策任务")
- A strategic observation about the field (e.g., "这篇论文的真正贡献是证明 VLA 性能下限可以通过数据质量而非模型规模来提升 — scaling law 叙事是不完整的")

Write each insight as a short paragraph (2-4 sentences) with a bold headline. Quality over quantity — one genuinely surprising insight beats three obvious ones.

---

## Output Format

Two tiers: **Concise** (default) and **Full** (when user says "完整版", "详细", "full report").

### Tier 1: Concise Report (default)

~500-800 words (小白 may be longer due to annotations). Optimized for "get the value fast." Structure:

```markdown
# 深度解读: [论文标题]

> **解读覆盖度**: [完整/部分/Lite] | **缺失内容**: [...] | **读者水平**: [小白/有一定基础/大师]

## 一句话总结
[sentence]

## 创新点（审计后）
1. [核心] ...
2. [支撑] ...

## 实验要点
| 实验 | 关键结果 | 说明什么 |
|...|...|...|

## 创新点验证
| 创新点 | 判定 | 证据 |
|...|...|...|

## 黄金洞察
**[洞察标题]**: [2-4 sentence paragraph]
(optional second insight)

## 总结评价
[one-paragraph verdict + who should read this]

## 与你的研究的联系
[1-3 bullet points connecting this paper to the user's own work — see "Connect to User's Research" below. Omit if no user context available.]
```

### Tier 2: Full Report (on request)

Complete deep reading with all 3 passes in full detail. Structure:

```markdown
# 深度解读: [论文标题]

> **解读覆盖度**: [完整/部分/Lite] | **缺失内容**: [...] | **读者水平**: [小白/有一定基础/大师]

## 论文信息
- **作者**: [list]
- **发表 / 年份**: [venue, year]
- **链接 / 来源**: [url or path]
- **标签**: [domain keywords]

---

## 1. 骨骼扫描 (X-Ray)

### 一句话总结
[sentence]

### 问题定位
[formalization + why hard]

### 创新点（审计后）
1. [核心] ...
2. [支撑] ...
3. [次要] ...

### 论文结构图
[structural map]

---

## 2. 方法解剖 (Surgery)

### 方法拆解
[component table + pipeline diagram]

### 关键公式解读
[equation → translation → intuition → design choice]

### 实验审计

#### 实验概览
[experiment overview table]

#### 训练数据
[training data analysis]

#### Baselines
[baseline table + fairness analysis]

#### Benchmarks & Metrics
[benchmark + metric analysis]

#### 结果分析
[results table + delta analysis]

#### 消融实验分析
[ablation table + interpretation]

#### 实验合理性控制
[validity control audit]

### 图表解读
[per-figure reading]

---

## 3. 批判性审查 (Audit)

### 创新点验证
| 创新点 | 判定 | 证据 |
|...|...|...|

### 优点
[genuine strengths]

### 弱点和有效性威胁
[specific weaknesses]

### 领域定位
[ancestors, competitors, predicted follow-ups]

### 可复用的洞察
- **技术**: ...
- **陷阱**: ...
- **实验设计**: ...
- **开放问题**: ...

### 黄金洞察
**[洞察标题]**: [2-4 sentence paragraph]

---

## 4. 总结评价

### 谁应该读这篇论文
[audience]

### 一句话评价
[your honest assessment]

## 与你的研究的联系
[connections to user's own work — see below]
```

### Connect to User's Research

After completing the reading, check for user context:
1. Read `MEMORY.md` and `AGENTS.md` (if available) for the user's research topic, active projects, and installed skills.
2. If relevant, add a "与你的研究的联系" section with 1-3 bullet points answering: **"这篇论文如何启发、挑战或支持你自己的研究工作？"**
3. Be specific — reference the user's actual project/research direction, not generic advice.
4. If no user context exists or the paper is unrelated to the user's field, omit this section silently.

---

## Critical Rules

1. **绝对不编造数字。** If you cannot find a specific result in the paper, say "原文中未找到" rather than guessing.
2. **区分作者声明和你的评价。** Use "论文声称" vs "本审计发现" to keep them separate.
3. **核心贡献深挖，无关内容略过。** Spend your depth budget on what makes the paper novel. Do not write 500 words about standard CNN backbones.
4. **如果你对论文的领域不确定，说出来** and focus on structural/logical analysis rather than domain-specific judgment.
5. **永远读附录（如果有的话）** — that is where the real details hide.
6. **使用论文的原有术语** — do not rename their concepts to your own terminology mid-analysis, it causes confusion.
7. **根据读者水平调整语言。** 小白模式：中文为主 + 术语注解 + 比喻。大师模式：精简高效。不要一刀切。
8. **实验审计是核心。** 对于大多数读者来说，"做了什么实验、怎么做的、结果如何、是否公平" 比方法细节更重要。不要敷衍实验部分。
9. **每个数字都要有来源。** 引用论文中的表格编号或页码，让读者可以核实。
10. **进度反馈。** 在执行过程中，告诉用户当前在哪个阶段（"正在提取 PDF 文本"、"正在做方法解剖"、"正在审计实验"），让用户知道进展。
11. **公式必须用 LaTeX 渲染。** 所有数学公式必须使用 LaTeX 格式，确保在 Obsidian 中美观渲染。行内公式用 `$...$`，行间公式用 `$$...$$`。绝对不要使用 Unicode 数学符号（如 `β`、`σ²`、`∇`）或纯文本公式（如 `x_t = √(1-β_t) x_0`），必须写为 `$\beta$`、`$\sigma^2$`、`$\nabla$`、`$x_t = \sqrt{1-\beta_t} x_0$`。

### LaTeX Formula Standards

When writing mathematical formulas in the report, follow these conventions:

**Inline vs Display:**
- Short formulas in text flow: `$x_t = \cos(t)x_0 + \sin(t)z$`
- Key standalone equations: `$$L(\theta) = \mathbb{E}_{x_0, \varepsilon, t} \left[ \|\varepsilon - \varepsilon_\theta(x_t, t)\|^2 \right]$$`

**Common substitutions (Unicode/plain → LaTeX):**
| Avoid | Use Instead |
|-------|-------------|
| `x_t`, `β_t`, `σ²` | `$x_t$`, `$\beta_t$`, `$\sigma^2$` |
| `√(x)` | `$\sqrt{x}$` |
| `∇`, `∂` | `$\nabla$`, `$\partial$` |
| `N(x; μ, σ²)` | `$\mathcal{N}(x; \mu, \sigma^2)$` |
| `E_{x}[...]` | `$\mathbb{E}_{x}[...]$` |
| `∥x∥²` or `||x||²` | `$\|x\|^2$` |
| `∑`, `∏`, `∫` | `$\sum$`, `$\prod$`, `$\int$` |
| `→`, `≈`, `≤`, `≥` | `$\to$`, `$\approx$`, `$\leq$`, `$\geq$` |
| `argmin`, `argmax` | `$\arg\min$`, `$\arg\max$` |
| `x^2`, `x^T` | `$x^2$`, `$x^T$` |
| `log`, `sin`, `cos`, `exp` | `$\log$`, `$\sin$`, `$\cos$`, `$\exp$` |

**Subscripts with multiple characters:** use braces: `$\varepsilon_\theta$` not `$\varepsilon_\theta$` (both work, but `$x_{t-1}$` is clearer than `$x_t-1$`).

**Fractions and large operators:**
- `$\frac{a}{b}$` for fractions
- `$\sum_{i=1}^{n}$` for sums
- `$\prod_{k=1}^{K}$` for products
- `$\int_{0}^{T}$` for integrals

**Spacing and punctuation:** LaTeX ignores spaces in math mode; use `\,` for thin space, `\;` for thick space if needed. Keep punctuation inside `$$...$$` blocks for display equations that end sentences.
