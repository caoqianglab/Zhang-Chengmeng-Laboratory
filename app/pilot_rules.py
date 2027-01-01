"""Conservative checks of stated questionnaire instructions on completed simulations.

Literal positive tests on earlier items may be joined by AND or by OR. Mixed
operators and ambiguous clauses remain manual. No user expression is executed.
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
_PREFIX = re.compile(
    _START + r"(?:(?P<cn>只有在?|仅在|仅当|只在|仅限|若|如果)\s*(?:(?:在|对)\s*)?"
    r"|(?:please +)?(?:(?:answer|complete|respond +to)(?: +this(?: +question| +item)?)? +)?"
    r"(?:only +if|only +(?:answer|complete)(?: +this(?: +question| +item)?)? +if) +)"
    rf"(?={_REF})", re.I)
_CN_TERM = re.compile(
    rf"(?P<src>{_REF})\s*(?:(?:中|题)\s*)?"
    r"(?P<op>选择了?|选了?|回答为?|答案是|答案为|包含|为|是|=|＝)\s*"
    rf"(?P<value>{_LABEL})", re.I)
_EN_TERM = re.compile(
    rf"(?P<src>{_REF})\s*(?P<op>is|equals|includes|contains|=)\s*(?P<value>{_LABEL})", re.I)
_CN_JOIN = re.compile(r"[ \t]*[，,]?[ \t]*(?P<join>并且|且|或者|或)[ \t]*")
_EN_JOIN = re.compile(r"(?:[ \t]*,[ \t]*|[ \t]+)(?P<join>and|or)[ \t]+", re.I)
_CN_END = re.compile(
    r"\s*(?:(?:时|后|的情况下)\s*)?(?:[，,]\s*)?"
    r"(?:才需|才|再|请|方可|需要)?(?:回答|填写|作答|填答)(?:本题|此题|以下问题)?" + _END)
_EN_END = re.compile(_END)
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


def _condition(text, previous, *, spans=None):
    refs = re.findall(_REF, text)
    if not refs:
        return None, None
    matches = list(_PREFIX.finditer(text))
    if not matches:
        return (None, "unclear") if _MAYBE_CONDITIONAL.search(text) else (None, None)
    if len(matches) != 1:
        return None, "unclear"
    prefix = matches[0]
    term, joiner, ending = ((_CN_TERM, _CN_JOIN, _CN_END) if prefix["cn"] else
                            (_EN_TERM, _EN_JOIN, _EN_END))
    pos, operator, tests = prefix.end(), None, []
    # Consume each literal before reading the connector. An option may itself
    # contain punctuation, "and" or "or". Never split the raw stem on those words.
    while True:
        m = term.match(text, pos)
        if not m:
            return None, "unclear"
        src = re.sub(r"\s+", "", m["src"]).upper()
        literal = m["value"]
        option = literal[1:-1] if literal[0] in "\"'“‘「『" else literal
        parent = previous.get(src)
        if not parent or parent["type"] not in ("single", "scale", "multi"):
            return None, "source"
        if parent.get("options", []).count(option) != 1:
            return None, "option"
        if parent["type"] == "multi" and m["op"].lower() not in (
                "includes", "contains", "选", "选择", "选了", "选择了", "包含"):
            return None, "unclear"
        if (src, option) in tests or (operator == "and" and parent["type"] != "multi"
                                      and any(ref == src for ref, _ in tests)):
            return None, "unclear"
        tests.append((src, option))
        connector = joiner.match(text, m.end())
        if not connector:
            break
        logic = "and" if connector["join"].lower() in ("and", "且", "并且") else "or"
        if operator and operator != logic:
            return None, "unclear"
        operator, pos = logic, connector.end()
    end = ending.match(text, m.end())
    if not end or len(tests) != len(refs):
        return None, "unclear"
    if re.match(r"[\s,，:：]*(?:and\b|or\b|unless\b|skip\b|do +not\b|leave +blank\b|且|并且|或者|或|同时)",
                text[end.end():], re.I):
        return None, "unclear"
    if prefix["cn"] in ("若", "如果") and not re.search(r"否则\s*(?:请)?跳过", text[end.end():]):
        return None, "unclear"
    if spans is not None:
        spans.append((prefix.start(), end.end()))
    return (operator, tuple(tests)), None


def compile_routes(questions, *, open_text=None):
    """Compile once per form. Keep no question or answer in a process-wide cache."""
    previous, routes = {}, {}
    for q in questions:
        spans = []
        condition, error = _condition(q["text"], previous, spans=spans)
        if condition or error:
            # Match the audit's treatment of ambiguous choice limits, including
            # their effect on downstream eligibility.
            _, count_error = _limits(q)
            routes[q["id"]] = (condition, error or count_error)
            # Only a separately punctuated, fully parsed opening condition
            # may be hidden on an eligible call. Preserve the source and limits.
            if open_text is not None and spans and not error and not count_error:
                start, end = spans[0]
                rest = q['text'][end:]
                if start == 0 and re.match(r'^(?:。|\.\s+)', rest):
                    body = re.sub(r'^(?:。|\.\s+)\s*', '', rest)
                    body = re.sub(r'(^|(?<=[。！？.!?]))\s*(?:否则(?:请)?跳过。?|otherwise[ ,]+skip\.?)\s*$',
                                  '', body, flags=re.I).strip()
                    if body:
                        open_text[q['id']] = body
        previous[q["id"]] = q
    return routes


def _evaluate(condition, questions, answers, states):
    """Three-valued tests. An excluded upstream answer cannot open a later branch."""
    operator, tests = condition
    unknown = None
    for src, option in tests:
        prior = states.get(src, True)
        if prior is False:
            hit = False
        elif prior is None:
            unknown = "source_unclear"
            continue
        elif src not in answers:
            unknown = "source_blank"
            continue
        else:
            values = _values(questions[src], answers[src])
            if not values:
                unknown = "source_invalid" if values is None else "source_blank"
                continue
            hit = option in values
        if operator == "or" and hit:
            return True, None
        if operator != "or" and not hit:
            return False, None
    if unknown:
        return None, unknown
    return operator != "or", None


def route_status(questions, answers, compiled=None):
    """Map only conditional item IDs to True/False/None for a partial response.

    A missing, blank or invalid parent leaves the route unknown unless another
    clause determines it. Only a structurally excluded parent is a definite miss.
    """
    routes = compile_routes(questions) if compiled is None else compiled
    indexed = {q["id"]: q for q in questions}
    states = {}
    for item, (condition, error) in routes.items():
        states[item] = None if error else _evaluate(condition, indexed, answers, states)[0]
    return states


def decision_details(block, answers, compiled, states):
    """Attach evidence only for rules that can be resolved outside this block."""
    evidence = {}
    for q in block:
        key = q['id']
        rule, error = compiled.get(key, (None, None))
        if not rule or error:
            continue
        op, terms = rule
        matched, missing, pending = [], [], False
        for src, label in terms:
            if states.get(src, True) is False:
                continue
            if src not in answers:
                pending = True
                continue
            value = answers[src]
            if states.get(src, True) is None or not value:
                missing.append(src)
            elif (label in value if isinstance(value, list) else label == value):
                matched.append(src)
        if states.get(key) is True:
            evidence[key] = dict(matched=list(dict.fromkeys(matched)))
        elif states.get(key) is None and missing and not pending:
            evidence[key] = dict(unresolved=list(dict.fromkeys(missing)))
    return evidence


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


def _review(rule, q, condition, indexed, states, responses, flags):
    """Each form contributes one routing status and at most one review reason."""
    for state, response in zip(states, responses):
        answers = response["answers"]
        reason = None
        value = _values(q, answers.get(q["id"]))
        active = True
        if condition:
            active, reason = _evaluate(condition, indexed, answers, state)
            state[q["id"]] = active
        if active is None:
            rule["unknown"] += 1
        elif not active:
            rule["ineligible"] += 1
            if value != ():
                reason = "unexpected"
        else:
            rule["eligible"] += 1
            if value == ():
                rule["blank"] += 1
                if condition or rule["minimum"]:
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
        "source_unclear": t("Upstream routing unresolved.", "上游分支未能判定。"),
        "source_invalid": t("Source selection invalid. Route unknown.", "来源选择无效，无法判断分支。"),
        "unexpected": t("Response given outside the stated branch.", "条件不满足，仍有作答。"),
        "blank": t("Blank on an applicable item.", "符合条件但未作答。"),
        "invalid": t("Invalid selection on an applicable item.", "符合条件但选择无效。"),
        "too_few": t("Fewer choices than the stated minimum.", "选择数低于下限。"),
        "too_many": t("More choices than the stated maximum.", "选择数高于上限。"),
    }
    indexed = {q["id"]: q for q in questions}
    routes = compile_routes(questions)
    states = [{} for _ in responses]
    rules, flags, skipped = [], [], []
    for q in questions:
        condition, condition_error = routes.get(q["id"], (None, None))
        bounds, count_error = _limits(q)
        if condition_error or count_error:
            if condition or condition_error:
                for state in states:
                    state[q["id"]] = None
            skipped.append([q["id"], errors[condition_error or count_error]])
            continue
        if not (condition or bounds):
            continue
        logic, tests = condition or (None, ())
        connector = " " + (logic or "").upper() + " "
        src = connector.join(k for k, v in tests) or None
        label = connector.join(v for k, v in tests) or None
        lo, hi = bounds or (None, None)
        kind = "conditional_count" if condition and bounds else "conditional" if condition else "count"
        rule = dict(id=q["id"], kind=kind, source=src, option=label, minimum=lo, maximum=hi,
                    n=len(responses), eligible=0, ineligible=0, unknown=0, blank=0, answered=0,
                    unexpected=0, invalid=0, too_few=0, too_many=0)
        if logic:
            rule.update(operator=logic, clauses=[dict(source=k, option=v) for k, v in tests])
        _review(rule, q, condition, indexed, states, responses, flags)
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

    def display(rule, field):
        if "clauses" not in rule:
            return rule[field]
        joiner = t(" AND ", " 且 ") if rule["operator"] == "and" else t(" OR ", " 或 ")
        return joiner.join(term[field] if field == "source" else "“" + term[field] + "”"
                           for term in rule["clauses"])

    table(t("Conditional routing", "条件跳题核查"),
          t("Match the named option literally, including its presence in a multi-select set. An explicit "
            "opt-out counts as a choice. An excluded branch cannot trigger a later match. A blank or "
            "invalid source leaves the test unresolved unless another clause determines the result.",
            "按指定选项原文核对，多选按包含判定。明确选择拒答等选项视为有作答。被排除的分支不能触发下游条件。"
            "来源回答空白或无效时，若其他子条件不足以判定，记为分支未知。"),
          t(["Item", "Source", "Required choice", "Forms", "Unknown", "Blank / applicable",
             "Answered / outside branch", "Invalid / applicable"],
            ["题号", "来源题", "触发选项", "答卷数", "分支未知", "空答 / 条件满足",
             "仍作答 / 条件不满足", "无效 / 条件满足"]),
          [[r["id"], display(r, "source"), display(r, "option"), r["n"], r["unknown"],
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
