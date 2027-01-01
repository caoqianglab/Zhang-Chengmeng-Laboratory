# Survey pilot · Version 1.8.6

[简体中文](#zh-cn) · [Return to the overview](../../README.md#pilot-checks-186) · [Pairwise results (CSV)](agreement-1.8.6.csv)

## What the comparison measures

The same 200 fictional adult profiles completed a 120-item questionnaire in Chinese in six independent runs. Each run reached 200 concurrent requests to DeepSeek Flash. Runs A, C and E used the provider default, with no temperature specified. Runs B, D and F requested a temperature of 0.35. The profile revision (`CN-200-v5`), questionnaire, rotation of options, context budget and system prompt were held constant. Each run began without access to responses from earlier runs.

Within each setting, [Compare runs](../../docs/Survey-pilot.md#5-compare-runs) evaluated the three possible pairs of runs. It compared 110 closed items, treating a multiple selection as a set. The ten free-text items were outside the agreement calculation. A skipped, missing, declined or inapplicable response contributes neither a match nor a mismatch.

| Setting | Same-profile matches / comparable answers | Agreement | Matched observations | Same profile | Different profiles | Gap in percentage points |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Provider default | 28,241 / 51,214 | 55.14% | 51,211 | 55.15% | 49.29% | 5.86 |
| Temperature 0.35 | 42,118 / 53,474 | 78.76% | 53,472 | 78.76% | 64.22% | 14.54 |

**Why the denominators differ.** An item can contribute to overall agreement when a single profile answers it in both runs. Comparing different profiles requires at least two such profiles. For each item, the workbench retains the profiles with valid answers in both runs and compares all ordered pairs of distinct profiles in that set. It weights the resulting rate by the number of retained profiles. The gap subtracts this baseline from same-profile agreement on exactly that set.

To reproduce the table from the [CSV](agreement-1.8.6.csv), group the rows by setting. Divide total matches by total comparable answers for overall agreement. For the contrast, divide the matched same-profile count by the matched denominator after summing both columns. Weight the cross-profile percentages by the matched denominators. Round after pooling. The [comparison code](../../app/pilot_repeat.py) defines the eligible observations.

## Routing and recovery

Each form contained 35 conditional items. The table counts individual follow-up items separately from forms that needed another pass.

| Run | Answered as applicable | Skipped by rule | Forms requiring another pass | Completed forms |
| --- | ---: | ---: | ---: | ---: |
| A | 3,063 | 3,937 | 3 | 200 |
| B | 3,286 | 3,714 | 0 | 200 |
| C | 3,042 | 3,958 | 2 | 200 |
| D | 3,278 | 3,722 | 1 | 200 |
| E | 3,008 | 3,992 | 3 | 200 |
| F | 3,245 | 3,755 | 0 | 200 |
| **Total** | **18,922** | **23,078** | **9** | **1,200** |

A follow-up in run E asked about alternative arrangements when a private space was unavailable. The first response was blank despite a qualifying answer. A single check returned a preference to postpone participation. The review log retained both responses. The final routing audit found no unresolved branches, responses outside the specified branches or eligible blanks.

These are descriptive software checks on synthetic responses. The comparisons share profiles and items. Their interpretation concerns this questionnaire, model and set of runs. Community consultation and participant studies are needed to assess the instrument in use.

---

<a name="zh-cn"></a>

# 问卷预试 · 1.8.6 版

[返回中文版介绍](../../README.md#pilot-checks-186-zh) · [各轮配对结果（CSV）](agreement-1.8.6.csv)

## 如何计算跨轮同答率

同一组 200 位虚构成年角色分六轮独立回答同一份 120 题中文问卷。每轮向 DeepSeek Flash 发出的并发请求均达到 200 个。A、C、E 轮使用服务商默认设置，请求中未指定温度。B、D、F 轮请求的温度为 0.35。两组使用相同的角色库（`CN-200-v5`）、问卷、选项轮换方式、上下文预算和系统提示词。每轮独立开始，不向模型提供以往轮次的回答。

使用[跨轮比较](../../docs/Survey-pilot.md#中文使用指南)功能，在每种设置内将三轮答卷两两配对，形成三组比较。计算涵盖 110 道封闭题，多选题须所选选项集合完全相同。10 道开放题不计入同答率。跳题、缺答、拒答和不适用均不计入分子或分母。

| 设置 | 同一角色同答次数 / 可比次数 | 总同答率 | 匹配后可比次数 | 同角色同答率 | 异角色同答率 | 差值（百分点） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 服务商默认 | 28,241 / 51,214 | 55.14% | 51,211 | 55.15% | 49.29% | 5.86 |
| 温度 0.35 | 42,118 / 53,474 | 78.76% | 53,472 | 78.76% | 64.22% | 14.54 |

**为什么会有两个分母？** 一道题只要有一位角色在两轮中均有效作答，就可以计算这位角色的答案是否一致。比较不同角色时，同一道题至少要有两位这样的角色。工作台逐题找出两轮均有效作答的角色，将其中不同角色的答案跨轮两两配对，计入两个方向，再按每题保留的角色数加权。用同一批角色在相同题目上的同答率减去这一异角色基准，得到表中的差值。

使用 [CSV 文件](agreement-1.8.6.csv)复算时，先按设置分组。各轮次对的同答次数之和除以可比次数之和，即为总同答率。计算差值时，将匹配后的同角色同答次数与匹配后的可比次数分别求和，再相除。异角色同答率则按匹配后的可比次数加权平均。先合并，再四舍五入。[比较程序](../../app/pilot_repeat.py)列出了纳入计算的条件。

## 跳题与补跑

每份问卷含 35 道条件题。下表分别统计后续题的作答情况与需要补跑的答卷份数。

| 轮次 | 符合条件并作答的题次 | 按规则跳过的题次 | 需要补跑的答卷 | 最终完成的答卷 |
| --- | ---: | ---: | ---: | ---: |
| A | 3,063 | 3,937 | 3 | 200 |
| B | 3,286 | 3,714 | 0 | 200 |
| C | 3,042 | 3,958 | 2 | 200 |
| D | 3,278 | 3,722 | 1 | 200 |
| E | 3,008 | 3,992 | 3 | 200 |
| F | 3,245 | 3,755 | 0 | 200 |
| **合计** | **18,922** | **23,078** | **9** | **1,200** |

E 轮有一道后续题询问找不到私密空间时更可行的替代安排。前题的答案已经满足条件，模型第一次却留了空。工作台单独复核一次，模型选择了“暂缓参与”。记录中同时保留了最初的空答和复核后的选择。最终校验时，所有分支均可确定，没有越支作答，也没有符合条件却留空的题目。

以上统计描述本次模拟预试。各组比较共用角色和题目，结果反映这份问卷在本次模型与设置下的表现。研究者还需结合社群意见和真人参与的研究，评估问卷在实际使用中的表现。
