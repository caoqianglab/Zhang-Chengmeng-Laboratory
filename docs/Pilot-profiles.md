# The 200 fictional profiles · 200 个虚构角色

## What to test

Imagine a survey asking whether care was “available”. P001 can book a video visit but shares a room with five others. P151 may miss the last ferry. P053 attends a general clinic with friends and avoids referrals after coercive counselling. Splitting the question into booking, privacy, travel and receipt of care can reveal where an answer changes meaning.

The 200 adults in [the bilingual panel](../app/pilot_profiles.py) have stable IDs P001–P200. Each has a separate life sketch and response style. The two languages describe the same people. Every sketch was written for pretesting. All names are fictional. The panel contains no participant records or transcribed testimony. The software checks distinct descriptions, and the model can still give matching answers when circumstances warrant them.

## Reading the same response in different settings

P025 shares a phone for orders and can use an older personal device after dinner. P134 has a locked phone yet uses a shared terminal for printing. Both could value privacy. Asking about the device in use, the setting and the last occasion can distinguish control over a screen from control over a stored record. P188 can prepare lessons alone and still be interrupted by a call. Access to a private space and a stretch of uninterrupted time are separate observations.

### Reading a profile

In **CN-200-v5** each person has a Chinese name and an English given name paired with the romanised family name. The [bilingual biographies](../app/pilot_portraits.py) follow the same lives in China. Select a name to read the full account, use the arrow keys to browse the filtered list and tick a checkbox to include a profile. The results view also links each form to its profile.

Each of the 200 people has a distinct routine and a recent example of how they weigh alternatives. The same account travels with every block, including repairs. Every model request includes family acceptance of gender identity, financial independence, education, relationship status and a personal example of a decision. Circumstances inform relevant choices. They do not prescribe answers. A family may pay tuition while opposing someone’s self-expression. Family views can be unknown even when friends are supportive. Education includes the current stage of study. Financial independence concerns everyday expenses. The four attributes are fictional design choices with no population weights. At 4K, or when long routing references crowd the context, the service retains the routine and these five details in a shorter account.

The export records the panel revision. In `CN-200-v3`, four sketches distinguish everyday settings more clearly and seven recast response instructions as everyday habits. A name used by a payroll department need not be the name used by customers. Sharing a tablet for homework tells us little about who can unlock a phone. A clinic preference does not determine where someone would complete an online questionnaire. Each sketch leaves other details open.

In `CN-200-v2`, 13 sketches include more detail on daily routines and the places or devices people use. Three descriptions replace references to particular questionnaire features with everyday habits. IDs, demographics, sampling strata and coercion histories are unchanged. Treat details absent from a sketch as unknown. When comparing runs, keep the panel revision, wording, option order and model settings with the results. Agreement on widely shared priorities can be informative. Review the items that account for it and the responses that differ before drawing conclusions about the profiles.

## How the panel was composed

The [2017 Chinese Transgender Population General Survey](https://chinadevelopmentbrief.org/publications/2017-chinese-transgender-population-general-survey-report/) and the [2021 National Transgender Health Survey report](https://cnlgbtdata.com/files/uploads/2023/01/2021%E5%85%A8%E5%9B%BD%E8%B7%A8%E6%80%A7%E5%88%AB%E5%81%A5%E5%BA%B7%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.pdf#page=7) describe the survey context. The 2021 report presents 7,625 valid responses from online recruitment. The numerical reference below uses the separate analytic inclusion criteria of [Wang et al., Nature Mental Health 1, 254–265 (2023), Table 1](https://doi.org/10.1038/s44220-023-00041-z), covering 7,576 respondents.

| Dimension | Published counts used | Profiles |
| --- | --- | ---: |
| Trans women | 136 + 2,688 of 6,355 | 89 |
| Trans men | 34 + 1,419 of 6,355 | 46 |
| Nonbinary or genderqueer people | 28 + 2,050 of 6,355 | 65 |
| Ages 18–24 | 130 + 4,511 of 6,255 adults | 148 |
| Ages 25 and above | 49 + 1,565 of 6,255 adults | 52 |
| Adult respondents reporting exposure to gender identity conversion practices | 130 + 49 of 6,255 adults | 6 |

Identity totals combine the two columns of Table 1 across all ages and use the three named categories as the denominator. No one reporting questioning, cross-dressing or another category was reassigned an identity. The adult denominator separately excludes those aged 17 or younger. Each margin was scaled to 200 and rounded by largest remainder. These are independent design targets. The online sample cannot establish population prevalence or joint distributions. The panel deliberately includes a range of older ages, occupations, incomes, living arrangements and access needs.

Six histories explore responses to coercion. Two involve confinement in a so-called correction institution, four involve other conversion practices. This split is a design choice. Accounts of [family pressure and barriers to care](https://www.amnesty.org/en/latest/campaigns/2019/05/chinese-transgender-forced-to-take-treatment-into-own-hands/) and [coercive institutions](https://www.scmp.com/magazines/post-magazine/long-reads/article/3110642/brutal-institutions-transforming-chinas-lgbt) informed themes such as loss of privacy, interrupted study and reluctance to share contact details. The scenarios allow different responses, including continued trust in particular people. They do not prescribe a diagnosis or a score.

The sampling fields describe this fixed panel. Their remaining counts are illustrative.

- `experience` records one highlighted circumstance. `institution` (2) and `conversion` (4) take priority. `pressure` (42) indicates family pressure without a specified intervention. `none` (152) means no such account in the sketch. An omitted event remains unknown.
- `support` describes current access to support across settings, with low (51), mixed (85) and high (64) levels. Support can coexist with past coercion.
- `setting` covers city (131), town (42) and rural (27) life. `region` spans seven broad areas of China. The exact ages, regional mix and support levels are illustrative choices.

Use these outputs to examine wording, response options, skip paths, omissions and sensitivity to profile selection. Keep the simulation label with every export. Repeated draws and model responses cannot supply independent human observations, evidence of psychometric validity, community approval or population estimates. Assess reliability and validity with consenting people in the intended setting.

## 如何预试

如果问题只问“是否能获得服务”，P001 可以预约视频问诊，但住在六人间。P151 可能赶不上末班船。P053 曾经历强迫扭转咨询，如今愿在朋友陪同下就诊，却仍会避开转诊。把问题拆成预约、隐私、交通和实际接受服务，就能看出同一个选项可能掩盖哪些差别。

[双语角色库](../app/pilot_profiles.py) 收录 200 个专为预试创作的成年虚构角色，编号 P001 至 P200。每人有独立的生活背景、性格和作答偏好。中英文按编号对应。角色姓名均为虚构，不包含真人问卷或访谈原话。测试会核对描述是否重复，相同处境下自然相同的回答可以保留。

## 同一个选择可以来自不同处境

P025 和家人轮用接单手机，晚饭后能独用一部旧手机。P134 的手机有锁，打印材料时却要在公用电脑上登录邮箱。两人都可能重视隐私。追问上一次具体用了什么设备、在哪里使用，可以帮助区分谁能看到屏幕和谁能查到记录。P188 可以独自备课，但朋友来电时仍会停下来。能否独处、能否连续支配一段时间也应分别考察。

### 阅读人物档案

**CN-200-v5** 为每位角色设置中文姓名和由英文名、中文姓氏拼音组成的英文姓名。[双语小传](../app/pilot_portraits.py) 描述同一人在中国的生活。点击姓名阅读完整小传，按左右方向键切换筛选范围内的人物，勾选复选框加入抽样。查看单份模拟答卷时也能打开相应小传。

200 人各有一段日常生活的叙述，记录作息、习惯和做决定时的取舍。常规作答与补跑均使用同一份档案。每个题段都附上家人对性别认同的接纳情况、经济独立程度、教育经历、婚恋状况和一个日常取舍实例。家人提供学费和接纳身份可能同时发生，也可能彼此分离。朋友支持并不说明家人态度已经明确。教育经历区分在读与已取得的学历，经济独立程度关注生活开销由谁承担。这些虚构设定帮助理解处境，不预设答案，也不作为总体权重。使用 4K 上下文或跳题引用过长时，软件使用精简版经历并保留上述信息。

导出结果会记录角色库版本。`CN-200-v3` 在 4 个角色中进一步区分不同生活场景，并把另外 7 个角色中暗示作答方式的描述改为日常习惯。结算单上的姓名和顾客平日的称呼可能不同。共用平板做功课，不能说明谁能解锁手机。偏好的就诊地点也不能决定在哪里填写线上问卷。其余未说明的信息保留为未知。

`CN-200-v2` 补充了 13 个场景中的日常安排、使用场所或设备细节，另有 3 条性格描述改用生活习惯表达，减少对问卷功能的暗示。编号、人口特征、抽样分层和既有强制干预经历均保持不变。角色资料未提及的经历视为未知。对照多次预试时，请同时保留角色库版本、题干、选项顺序和模型设置。共同需求可能带来相似回答，宜逐项查看一致与分歧分别出现在哪里。

## 构成依据

背景资料包括[《2017 中国跨性别群体生存现状调查报告》](https://chinadevelopmentbrief.org/publications/2017-chinese-transgender-population-general-survey-report/)和[《2021 全国跨性别健康调研报告》](https://cnlgbtdata.com/files/uploads/2023/01/2021%E5%85%A8%E5%9B%BD%E8%B7%A8%E6%80%A7%E5%88%AB%E5%81%A5%E5%BA%B7%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.pdf#page=7)。后者汇总网络招募所得的 7,625 份有效问卷。下表按 [Wang 等发表于 Nature Mental Health 的论文表 1](https://doi.org/10.1038/s44220-023-00041-z) 复算，该文依自身纳入标准分析了 7,576 份答卷。

| 维度 | 论文表 1 对应人数 | 角色数 |
| --- | --- | ---: |
| 跨性别女性 | （136 + 2,688）/ 6,355 | 89 |
| 跨性别男性 | （34 + 1,419）/ 6,355 | 46 |
| 非二元或性别酷儿 | （28 + 2,050）/ 6,355 | 65 |
| 18 至 24 岁 | （130 + 4,511）/ 6,255 名成人 | 148 |
| 25 岁及以上 | （49 + 1,565）/ 6,255 名成人 | 52 |
| 报告过性别认同扭转经历的成年受访者 | （130 + 49）/ 6,255 名成人 | 6 |

身份构成合并表 1 两列，采用原表全年龄的三个明确身份类别为分母，不替尚在探索、选择易装或其他选项的人推定身份。年龄和扭转经历以排除 17 岁及以下受访者后的成人为分母。各维度独立按比例缩放至 200 人，再用最大余数法取整。网络样本不能确定人口比例或这些因素的联合分布。为检验问卷是否兼顾不同处境，创作中还纳入了不同年龄、职业、收入、居住安排和无障碍需求。

六人涉及强制扭转经历，其中两人曾遭所谓“矫正”机构限制自由，四人经历其他形式的扭转。这一拆分由预试场景设计决定。[家庭压力与求医处境](https://www.amnesty.org/en/latest/campaigns/2019/05/chinese-transgender-forced-to-take-treatment-into-own-hands/)和[强制机构报道](https://www.scmp.com/magazines/post-magazine/long-reads/article/3110642/brutal-institutions-transforming-chinas-lgbt)提示了隐私受损、学业中断、回避提供联系方式等问题。角色仍可能信任特定的人，描述不预设诊断或量表得分。

以下抽样字段用于在角色库内检验不同情境，人数均为设计值。

- `experience` 标记一项突出经历，优先记录强制机构（2 人）和其他扭转（4 人）。家庭压力（42 人）未指定扭转干预。其余 152 人的 `none` 表示没有相关描述，未提及的经历仍属未知。
- `support` 表示当下能获得的支持，较少 51 人、因场景而异 85 人、较充分 64 人。曾经历强制干预的人现在也可能获得充分支持。
- `setting` 包括城市 131 人、城镇 42 人和乡村 27 人。`region` 覆盖七个大区。具体年龄、地区和支持情况均为情境设计。

预试可用于检查题意、选项、跳题、漏答及更换抽样方案后的变化。导出和转交时请保留模拟标识。重复抽取或多次生成不能增加独立真人样本，也不能证明量表信效度、社群认可或人口比例。信效度需要在目标场景中由知情同意的真实参与者检验。
