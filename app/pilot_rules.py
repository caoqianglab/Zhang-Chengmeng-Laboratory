"""Conservative checks of stated questionnaire instructions on completed simulations.

Only literal positive routing to a previous item and explicit choice-count
instructions are evaluated. The checks neither infer intent nor repair answers.
"""
from collections import defaultdict
import re


# Require self-contained instructions. Do not infer a branch from a reference
# appearing in ordinary question text or from an option number.
_START = r"(?:^|(?<=[。！？.!?；;，,：:（(【\[\n]))[ \t]*"
_END = r"[ \t]*(?=$|[。！？.!?；;，,：:）)】\]\n])"
_REF = r"(?<![A-Za-z0-9])[Qq]\s*[1-9][0-9]{0,2}(?![0-9])"
_LABEL = (
    r"""“[^“”\n]{1,240}”|‘[^‘’\n]{1,240}’|"[^"\n]{1,240}"|'[^'\n]{1,240}'|"""
    r"「[^「」\n]{1,240}」|『[^『』\n]{1,240}』|[0-9]{1,3}|yes|no|是|否"
)
_CN = (
    r"(?P<cn>只有在?|仅在|仅当|只在|仅限|若|如果)\s*(?:(?:在|对)\s*)?"
    rf"(?P<cn_ref>{_REF})\s*(?:(?:中|题)\s*)?"
    r"(?P<cn_op>选择了?|选了?|回答为?|答案是|答案为|为|是|=|＝)\s*"
    rf"(?P<cn_value>{_LABEL})\s*(?:(?:时|后|的情况下)\s*)?(?:[，,]\s*)?"
    r"(?:才需|才|再|请|方可|需要)?(?:回答|填写|作答|填答)(?:本题|此题|以下问题)?"
)
_EN = (
    r"(?:please +)?(?:(?:answer|complete|respond +to)(?: +this(?: +question| +item)?)? +)?"
    r"(?:only +if|only +(?:answer|complete)(?: +this(?: +question| +item)?)? +if) +"
    rf"(?P<en_ref>{_REF})\s*(?P<en_op>is|equals|includes|contains|=)\s*(?P<en_value>{_LABEL})"
)
_WHEN = re.compile(_START + "(?:" + _CN + "|" + _EN + ")" + _END, re.I)
_MAYBE_CONDITIONAL = re.compile(r"only +if|only +answer|if +Q|只有|仅在|仅当|只在|仅限|若|如果|跳过|时(?:请)?回答|skip|unless", re.I)

_NUMBERS = {word: n for n, word in enumerate(
    "zero one two three four five six seven eight nine ten".split())}
_NUMBERS.update({word: n for n, word in enumerate("零一二三四五六七八九十")})
_NUMBERS["两"] = 2
_NUM = r"(?:[0-9]{1,2}|[０-９]{1,2}|" + "|".join(_NUMBERS) + ")"
_COUNT_CN = (
    r"(?:请|可|需)?(?P<cn_limit>最多|至多|最少|至少|限|仅|恰好)?(?:可|需)?选(?:择)?\s*"
    rf"(?P<cn_low>{_NUM})(?:\s*(?:至|到|[-–—~～])\s*(?P<cn_high>{_NUM}))?\s*(?:项|个选项|个)"
)
_COUNT_EN = (
    r"(?:please +)?(?:select|choose|pick|mark) +"
    r"(?:(?P<en_limit>up +to|at +most|no +more +than|at +least|exactly|between) +)?"
    rf"(?P<en_low>{_NUM})(?:\s*(?P<link>to|[-–—]|and)\s*(?P<en_high>{_NUM}))?"
    r"(?: +(?:items?|options?|choices?|responses?|answers?))?"
)
_COUNT = re.compile(_START + "(?:" + _COUNT_CN + "|" + _COUNT_EN + ")" + _END, re.I)


def _condition(text, previous):
    matches = list(_WHEN.finditer(text))
    if not matches:
        if re.search(_REF, text) and _MAYBE_CONDITIONAL.search(text):
            return None, "unclear"
        return None, None
    if len(matches) != 1 or len(re.findall(_REF, text)) != 1:
        return None, "unclear"
    match = matches[0]
    if re.match(r"[\s,，:：]*(?:and\b|or\b|unless\b|skip\b|do +not\b|leave +blank\b|且|并且|或者|或|同时)",
                text[match.end():], re.I):
        return None, "unclear"
    if match["cn"] in ("若", "如果") and not re.search(r"否则\s*(?:请)?跳过", text[match.end():]):
        return None, "unclear"
    src = re.sub(r"\s+", "", match["cn_ref"] or match["en_ref"]).upper()
    literal = match["cn_value"] or match["en_value"]
    option = literal[1:-1] if literal[0] in "\"'“‘「『" else literal
    parent = previous.get(src)
    if not parent or parent["type"] not in ("single", "scale", "multi"):
        return None, "source"
    if parent.get("options", []).count(option) != 1:
        return None, "option"
    operator = (match["cn_op"] or match["en_op"]).lower()
    if parent["type"] == "multi" and operator not in ("includes", "contains", "选", "选择", "选了", "选择了"):
        return None, "unclear"
    return (src, option), None


def _number(word):
    return int(word) if word.isdecimal() else _NUMBERS[word.lower()]


def _limits(q):
    hits = list(_COUNT.finditer(q["text"]))
    if not hits:
        return None, None
    if len(hits) != 1 or q["type"] not in ("multi", "single", "scale"):
        return None, "count"
    match = hits[0]
    kind = " ".join((match["cn_limit"] or match["en_limit"] or "").lower().split())
    n = _number(match["cn_low"] or match["en_low"])
    high = match["cn_high"] or match["en_high"]
    if high:
        if kind not in ("", "between", "限") or ((match["link"] or "").lower() == "and") != (kind == "between"):
            return None, "count"
        lo, hi = n, _number(high)
    elif kind in ("最多", "至多", "限", "up to", "at most", "no more than"):
        lo, hi = None, n
    elif kind in ("最少", "至少", "at least"):
        lo, hi = n, None
    elif kind == "between" or match.group().strip().startswith("可选"):
        return None, "count"
    else:
        lo = hi = n
    if not (0 <= (lo or 0) <= (hi if hi is not None else len(q["options"])) <= len(q["options"])):
        return None, "count"
    if q["type"] != "multi":
        return (None, None) if lo in (None, 1) and hi in (None, 1) else (None, "count")
    return (lo, hi), None


def _values(q, raw):
    """A tuple of selected labels, () for a blank, and None for malformed data."""
    if raw is None or raw == "" or (isinstance(raw, str) and not raw.strip()):
        return ()
    if q["type"] == "text":
        return (raw,) if isinstance(raw, str) else None
    options = q["options"]
    if isinstance(raw, list):
        if q["type"] != "multi":
            return None
        parts = raw
    elif isinstance(raw, str):
        if q["type"] == "multi" and raw not in options:
            parts = [part.strip() for part in re.split("[;；]", raw)]
        else:
            parts = [raw]
    else:
        return None
    if (not all(isinstance(x, str) and x in options for x in parts)
            or len(set(parts)) != len(parts)):
        return None
    return tuple(parts)


def _review(rule, q, parent, responses, flags):
    """Each form contributes one routing status and at most one review reason."""
    for response in responses:
        answers = response["answers"]
        reason = None
        value = _values(q, answers.get(q["id"]))
        trigger = _values(parent, answers.get(rule["source"])) if parent else ()
        if parent and not trigger:
            rule["unknown"] += 1
            reason = "source_invalid" if trigger is None else "source_blank"
        elif parent and rule["option"] not in trigger:
            rule["ineligible"] += 1
            if value != ():
                reason = "unexpected"
        else:
            rule["eligible"] += 1
            if value == ():
                rule["blank"] += 1
                if parent or rule["minimum"]:
                    reason = "blank"
            elif value is None:
                reason = "invalid"
            else:
                rule["answered"] += 1
                if rule["minimum"] is not None and len(value) < rule["minimum"]:
                    reason = "too_few"
                elif rule["maximum"] is not None and len(value) > rule["maximum"]:
                    reason = "too_many"
        if reason:
            if reason in ("unexpected", "invalid", "too_few", "too_many"):
                rule[reason] += 1
            flags.append({"id": response["id"], "item": q["id"], "reason": reason})


def audit(questions, responses, zh=False):
    """Review explicit instructions against the original, validated simulated forms."""
    def t(en, cn):
        return cn if zh else en

    errors = {
        "source": t("The source must be an earlier choice item.", "须明确引用在前的选择题。"),
        "option": t("No unique exact match for the source choice.", "引用选项未与来源题选项逐字唯一匹配。"),
        "unclear": t("Check the routing instructions manually.", "跳题条件不明确，请人工核查。"),
        "count": t("Check item type, count bounds and options.", "请核对题型、选择数限制与可用选项。"),
    }
    reasons = {
        "source_blank": t("Source unanswered. Route unknown.", "来源题空白，无法判断分支。"),
        "source_invalid": t("Source selection invalid. Route unknown.", "来源选择无效，无法判断分支。"),
        "unexpected": t("Response given outside the stated branch.", "条件不满足，仍有作答。"),
        "blank": t("Blank on an applicable item.", "符合条件但未作答。"),
        "invalid": t("Invalid selection on an applicable item.", "符合条件但选择无效。"),
        "too_few": t("Fewer choices than the stated minimum.", "选择数低于下限。"),
        "too_many": t("More choices than the stated maximum.", "选择数高于上限。"),
    }
    previous, rules, flags, skipped = {}, [], [], []
    for q in questions:
        condition, condition_error = _condition(q["text"], previous)
        bounds, count_error = _limits(q)
        previous[q["id"]] = q
        if condition_error or count_error:
            skipped.append([q["id"], errors[condition_error or count_error]])
            continue
        if not (condition or bounds):
            continue
        src, label = condition or (None, None)
        lo, hi = bounds or (None, None)
        kind = "conditional_count" if condition and bounds else "conditional" if condition else "count"
        rule = dict(id=q["id"], kind=kind, source=src, option=label, minimum=lo, maximum=hi,
                    n=len(responses), eligible=0, ineligible=0, unknown=0, blank=0, answered=0,
                    unexpected=0, invalid=0, too_few=0, too_many=0)
        _review(rule, q, previous.get(src), responses, flags)
        rules.append(rule)

    sections, notes = [], []

    def table(title, note, columns, rows):
        if rows:
            sections.append(dict(title=title, note=note, columns=columns, rows=rows))

    if rules or skipped:
        notes.append(t(
            f"Checked {len(rules)} items with explicit instructions across {len(responses)} returned simulated "
            f"forms. {len(flags)} item–profile combinations warrant review. Blank or withheld answers can "
            "be intentional. Original answers and scores are unchanged.",
            f"在 {len(responses)} 份模拟答卷中核查了 {len(rules)} 道指令明确的题，"
            f"有 {len(flags)} 条题目与角色组合供复核。空白可能源于自主不答。保留原始模拟回答和计分。"))
    if skipped:
        notes.append(t(f"Check instructions manually on {len(skipped)} additional items.",
                       f"另有 {len(skipped)} 道题的指令须人工核查。"))

    table(t("Conditional routing", "条件跳题核查"),
          t("Match the named option literally, including its presence in a multi-select set. An explicit "
            "opt-out counts as a recorded choice. Missing or invalid source responses leave the route "
            "unknown. Applicable blanks and out-of-branch answers use different denominators.",
            "按指定选项原文核对，多选题按是否包含该项判定。明确选择拒答等选项视为有作答。来源回答空白或无效时"
            "无法判定分支。应答范围内的空白和条件不满足时的作答分别以各自分支为分母。"),
          t(["Item", "Source", "Required choice", "Forms", "Unknown", "Blank / applicable",
             "Answered / outside branch", "Invalid / applicable"],
            ["题号", "来源题", "触发选项", "答卷数", "分支未知", "空答 / 条件满足",
             "仍作答 / 条件不满足", "无效 / 条件满足"]),
          [[r["id"], r["source"], r["option"], r["n"], r["unknown"],
            f'{r["blank"]} / {r["eligible"]}', f'{r["unexpected"]} / {r["ineligible"]}',
            f'{r["invalid"]} / {r["eligible"]}'] for r in rules if r["source"]])
    table(t("Number of choices", "多选题选择数核查"),
          t("Count distinct choices in valid, nonblank answers on the applicable branch. Count blanks "
            "separately. A maximum alone does not require an answer. Dashes denote unstated bounds.",
            "只在适用分支的有效非空回答中核对选择数，不重复计数。空答单列。仅设上限不会自动要求作答。"
            "破折号表示未规定该界限。"),
          t(["Item", "Minimum", "Maximum", "Applicable", "Blank", "Invalid", "Checked", "Below", "Above"],
            ["题号", "下限", "上限", "适用数", "空答", "无效", "已核对", "低于下限", "高于上限"]),
          [[r["id"], r["minimum"] if r["minimum"] is not None else "—",
            r["maximum"] if r["maximum"] is not None else "—", r["eligible"], r["blank"],
            r["invalid"], r["answered"], r["too_few"], r["too_many"]]
           for r in rules if r["kind"] != "conditional"])
    grouped = defaultdict(list)
    for flag in flags:
        grouped[(flag["item"], flag["reason"])].append(flag["id"])
    table(t("Instructions to review by profile", "按角色复核作答"),
          t("Each row lists up to 30 synthetic profile IDs for a single item and reason. Use the answer "
            "sheet to inspect the original choices.", "每行按题目与原因列出最多 30 个模拟角色编号，可在应答明细核对原答。"),
          t(["Item", "Reason", "Profiles in row", "Profile IDs"], ["题号", "复核原因", "本行角色数", "角色编号"]),
          [[item, reasons[reason], len(ids[i:i+30]), ", ".join(ids[i:i+30])]
           for (item, reason), ids in grouped.items() for i in range(0, len(ids), 30)])
    table(t("Unresolved instructions", "待核对的题目指令"),
          t("These items are excluded from automatic instruction checks. Complex branching and free-form "
            "instructions require separate review.", "这些题未作自动规则核查。复杂分支和自由表述的指令须另行核对。"),
          t(["Item", "Review"], ["题号", "核查内容"]), skipped)
    return dict(rules=rules, flags=flags, sections=sections, notes=notes)
