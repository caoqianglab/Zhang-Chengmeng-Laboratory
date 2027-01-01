"""Descriptive diagnostics for simulated pilots. All processing stays in memory.

Ordinal items use the order of the displayed categories. Every result is
conditional on the selected scenarios and item coding. These statistics are
not estimates of reliability, construct validity or prevalence in people.
"""
from collections import Counter
import math
import re
import unicodedata

import numpy as np

_MAX_PROFILES = 200
_MAX_ITEMS = 200
_MAX_PAIRS = 200
_N_PERM = 199
_SEED = 3719
# Exact category matches only. In particular, neutral and uncertain responses
# may be substantive choices. A blank is distinct from a selected refusal.
_EXCLUDED = frozenset({
    "不适用", "不適用", "不愿回答", "不愿作答", "不想回答", "不便回答", "不方便回答",
    "不願回答", "无法回答", "无法作答", "不愿透露", "不想透露", "不便透露", "拒答", "拒绝回答", "跳过", "跳過", "未作答",
    "na", "n/a", "not applicable", "does not apply", "not relevant", "prefer not to say",
    "prefer not to answer", "i prefer not to answer", "prefer not to respond", "decline",
    "prefer not to disclose", "i prefer not to say", "i prefer not to respond", "not applicable to me",
    "declined", "decline to answer", "unable to answer", "skip", "skipped", "no response"
})


def _excluded(label):
    value = re.sub(r"^(?:\d{1,3}|[A-Za-z])\s*[\-—.．:：、)）=]\s*", "", label.strip())
    return value.casefold().rstrip(".。") in _EXCLUDED


def _fraction(num, den):
    return num / den if den else None


def _pct(value):
    return "—" if value is None else f"{value:.2%}"


def _fmt(value):
    return "—" if value is None else format(value, ".5g")


def _as_text(value):
    if value is None:
        return ""
    if isinstance(value, (str, int, float)) and not isinstance(value, bool):
        if isinstance(value, float) and not math.isfinite(value):
            return ""
        return str(value).strip()
    return None


def _decode(value, kind, options):
    """Return a tuple, an empty tuple for blank, or None for an invalid response."""
    if isinstance(value, list):
        if kind != "multi" or len(value) > 50:
            return None
        parts = [_as_text(part) for part in value]
    else:
        answer = _as_text(value)
        if answer is None:
            return None
        if kind == "multi" and answer not in options:
            parts = [s.strip() for s in re.split("[;；]", answer)]
        else:
            parts = [answer]
    if None in parts:
        return None
    parts = tuple(sorted(set(filter(None, parts))))
    if not parts:
        return ()
    if kind != "text" and options and any(v not in options for v in parts):
        return None
    return parts


def _validate(data, t):
    questions = data.get("questions")
    responses = data.get("responses")
    if not isinstance(questions, list) or not 1 <= len(questions) <= _MAX_ITEMS:
        raise ValueError(t("Use 1–200 items.", "请提供 1–200 道题。"))
    if not isinstance(responses, list) or len(responses) > _MAX_PROFILES:
        raise ValueError(t("Use at most 200 profiles.", "最多使用 200 个模拟角色。"))
    for batch in (questions, responses):
        ids = set()
        for row in batch:
            ident = row.get("id") if isinstance(row, dict) else None
            if (not isinstance(ident, str) or not ident.strip() or len(ident) > 128
                    or ident.strip() != ident or ident in ids):
                raise ValueError(t("Use distinct nonempty item and profile identifiers.",
                                   "题目编号与角色编号须分别非空且不重复。"))
            ids.add(ident)
    for row in responses:
        if not isinstance(row.get("answers"), dict):
            raise ValueError(t("Each profile needs an answer mapping.", "请核查每个角色的作答记录。"))
    for q in questions:
        choices = q.get("options", [])
        if (q.get("type") not in ("single", "multi", "text", "scale")
                or not isinstance(q.get("text", ""), str)
                or not isinstance(q.get("construct", ""), str)
                or not isinstance(q.get("reverse", False), bool)
                or not isinstance(choices, list) or len(choices) > 50):
            raise ValueError(t("Check item types, response options and scoring keys.",
                               "请核查题型、选项及计分方向。"))
        labels = [_as_text(label) for label in choices]
        if not all(labels) or len(set(labels)) != len(labels):
            raise ValueError(t("Use distinct, nonempty category labels.", "选项须非空且互不重复。"))
    return questions, responses


def _normalize_answer(value):
    """Language-agnostic comparison key. Never exported or used for scoring."""
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", value).casefold())


_TEXT_SKIP = {_normalize_answer(x) for x in _EXCLUDED}


def _concentration(values, kind, options, selected):
    # Multiplicity is by distinct forms. In multiple-response items a dominant
    # individual option can disappear in the distribution of entire sets.
    counts = Counter(x for x in values if x)
    n = sum(counts.values())
    mode = max(counts.values(), default=0)
    flags = []
    if kind == "multi" and n >= 5:
        flags = [{"position": pos, "count": selected[label]} for pos, label in enumerate(options, 1)
                 if 5 * selected[label] >= 4 * n]
    return {"n": n, "distinct": len(counts), "mode_count": mode, "fraction": _fraction(mode, n),
            "high": n >= 5 and 5 * mode >= 4 * n, "frequent_options": flags}


def _pair_count(n):
    return n * (n - 1) // 2


def _bigram_intersection(words):
    """Exact multiset intersections for distinct normalized strings in one item.

    A repeated bigram contributes a new column per occurrence rank. Sparse
    multiplication counts the minimum of the two multiplicities for each
    bigram. This keeps the dense allocation bounded by 200 x 200.
    """
    from scipy.sparse import csr_matrix
    vocab, indices, offsets = {}, [], [0]
    for word in words:
        counts = {}
        for j in range(len(word) - 1):
            gram = word[j:j + 2]
            counts[gram] = occurrence = counts.get(gram, 0) + 1
            indices.append(vocab.setdefault((gram, occurrence), len(vocab)))
        offsets.append(len(indices))
    bag = csr_matrix((np.ones(len(indices), dtype=np.int32), indices, offsets),
                     shape=(len(words), len(vocab)))
    return (bag @ bag.T).toarray()


def _repetition(key, texts, ids):
    """Count same-question text matches. Keep at most one example of each type."""
    by_text = {}
    for value, pid in zip(texts, ids):
        if value:
            by_text.setdefault(value, []).append(pid)
    n = sum(map(len, by_text.values()))
    exact = sum(_pair_count(len(group)) for group in by_text.values())
    words = [word for word in by_text if 10 <= len(word) <= 2000]
    n_long = sum(len(by_text[w]) for w in words)
    distinct_pairs = _pair_count(n_long) - sum(_pair_count(len(by_text[w])) for w in words)
    result = dict(id=key, n=n, possible=_pair_count(n), exact=exact,
                  long_n=n_long, near_eligible=distinct_pairs, near=0, examples=[])
    if exact:
        first = next(group for group in by_text.values() if len(group) > 1)
        result["examples"].append(dict(a=first[0], b=first[1], exact=True, dice=None))
    if distinct_pairs:
        shared = _bigram_intersection(words)
        i, j = np.triu_indices(len(words), 1)
        sizes = np.array([len(w)-1 for w in words])
        total = sizes[i] + sizes[j]
        twice = 2 * shared[i, j]
        hit = 5 * twice >= 4 * total
        if hit.any():
            multiplicities = np.array([len(by_text[w]) for w in words])
            result["near"] = int((multiplicities[i[hit]] * multiplicities[j[hit]]).sum())
            best = int(np.argmax(twice / total))
            a, b = by_text[words[i[best]]][0], by_text[words[j[best]]][0]
            result["examples"].append(dict(a=a, b=b, exact=False, shared=int(twice[best] // 2),
                                           total=int(total[best]), dice=float(twice[best] / total[best])))
    return result


def _item(q, responses):
    """Audit the original selections separately from the direction of scoring."""
    key, kind = q["id"], q["type"]
    options = [_as_text(v) for v in q.get("options", [])] if kind != "text" else []
    allowed = set(options)
    levels = [x for x in options if not _excluded(x)] if kind == "scale" else []
    reverse = kind == "scale" and q.get("reverse", False)
    rank = {label: i + 1 for i, label in enumerate(levels[::-1] if reverse else levels)}
    if len(rank) < 2:
        rank = {}
    n = len(responses)
    blank = invalid = nonresponse = 0
    counts = Counter()
    scores = np.full(n, np.nan)
    tokens = np.zeros(n, dtype=np.int32)
    seen = {}
    texts = [""] * n if kind == "text" else None
    selected = Counter()
    for index, row in enumerate(responses):
        values = _decode(row["answers"].get(key), kind, allowed)
        if values is None or (texts is not None and values and len(values[0]) > 2000):
            invalid += 1
        elif not values:
            blank += 1
        else:
            if options:
                counts.update(values)
            if any(_excluded(v) for v in values):
                nonresponse += 1
                continue
            if texts is not None:
                key_text = _normalize_answer(values[0])
                if key_text not in _TEXT_SKIP:
                    texts[index] = key_text
            elif kind == "multi":
                selected.update(values)
            # Preserve the whole-form criterion of exact, trimmed responses.
            tokens[index] = seen.setdefault(values, len(seen) + 1)
            if rank:
                scores[index] = rank[values[0]]
    valid = n - blank - invalid
    n_score = int(np.isfinite(scores).sum())
    record = {
        "id": key, "type": kind, "n": n, "valid": valid, "missing": blank,
        "invalid": invalid, "nonresponse": nonresponse, "missing_rate": _fraction(blank, n),
        "scored": n_score, "reverse": reverse,
        "floor": _fraction(int((scores == 1).sum()), n_score),
        "ceiling": _fraction(int((scores == len(rank)).sum()), n_score),
        "options": [{"label": label, "count": counts[label], "fraction": _fraction(counts[label], valid),
                     "score": rank.get(label), "excluded": _excluded(label)} for label in options]
    }
    record["concentration"] = _concentration(texts if texts is not None else tokens, kind, options, selected)
    return record, scores, tokens, texts


def _alpha(k, trace, total):
    if k < 2 or total <= 0:
        return None
    return float(k * (total - trace) / ((k - 1) * total))


def _r(cross, a, b):
    if a <= 0 or b <= 0:
        return None
    return max(-1.0, min(1.0, float(cross) / math.sqrt(a * b)))


def _structure(x, corr, out):
    # Screening guards, not general sample-size recommendations. No imputation,
    # matrix smoothing or forced factor solution when the data are degenerate.
    n, k = x.shape
    if k < 3 or n < max(20, k + 1):
        out["status"] = "small"
        return
    if corr is None:
        out["status"] = "constant"
        return
    try:
        eig = np.linalg.eigvalsh(corr)
        if eig[0] <= eig[-1] * 1e-10:
            out["status"] = "singular"
            return
        precision = np.linalg.inv(corr)
        norm = np.sqrt(np.diag(precision))
        partial = -precision / np.outer(norm, norm)
        squared = np.square(corr)
        np.fill_diagonal(squared, 0)
        np.fill_diagonal(partial, 0)
        cp = float(squared.sum())
        both = cp + float(np.square(partial).sum())
        out["kmo"] = cp / both if both else None
        if k > 30:
            out["status"] = "wide"
            return
        # Permute each standardized column independently. Sorting before
        # resampling makes the null comparison invariant to respondent order.
        z = np.sort(x - x.mean(axis=0), axis=0)
        z /= np.linalg.norm(z, axis=0)
        rng = np.random.Generator(np.random.PCG64(_SEED))
        perm = rng.permuted(np.broadcast_to(z, (_N_PERM, n, k)), axis=1)
        null = np.linalg.eigvalsh(perm.transpose(0, 2, 1) @ perm)[:, ::-1]
        # Upper 5% Monte Carlo cutoff, order statistic 190 of 199.
        threshold = np.sort(null, axis=0)[189]
        observed = eig[::-1]
        retain = 0
        for value, cutoff in zip(observed, threshold):
            if value <= cutoff + 1e-12:
                break
            retain += 1
        out.update(status="ok", parallel={"permutations": _N_PERM, "seed": _SEED,
                                         "observed": observed.tolist(), "threshold": threshold.tolist(),
                                         "leading": retain})
    except np.linalg.LinAlgError:
        out["status"] = "singular"


def _scale(name, members):
    ids = [key for key, _ in members]
    values = np.column_stack([scores for _, scores in members])
    x = values[np.isfinite(values).all(axis=1)]
    n, k = x.shape
    out = {"construct": name, "items": ids, "n": n, "alpha": None,
           "alpha_standardized": None, "split_r": None, "spearman_brown": None,
           "kmo": None, "parallel": None, "status": "insufficient", "constant": [],
           "diagnostics": [{"id": key, "item_rest": None, "alpha_deleted": None} for key in ids]}
    if n < 3 or k < 2:
        return out
    # Entries in G are n(n-1) times the sample covariance. Computing with
    # integer-valued ranks preserves exact zero variances and cancellation.
    sums = x.sum(axis=0)
    g = n * (x.T @ x) - np.outer(sums, sums)
    var = np.diag(g)
    total = g.sum()
    trace = var.sum()
    out["alpha"] = _alpha(k, trace, total)
    corr = None
    out["constant"] = [ids[i] for i in range(k) if not var[i]]
    if np.all(var > 0):
        corr = g / np.sqrt(np.outer(var, var))
        std_total = corr.sum()
        if std_total > 1e-12 * k:
            out["alpha_standardized"] = _alpha(k, k, std_total)
    for row, cov_sum, variance in zip(out["diagnostics"], g.sum(axis=0), var):
        rest = total - 2 * cov_sum + variance
        row["item_rest"] = _r(cov_sum - variance, variance, rest)
        row["alpha_deleted"] = _alpha(k - 1, trace - variance, rest)
    split = _r(g[::2, 1::2].sum(), g[::2, ::2].sum(), g[1::2, 1::2].sum())
    out["split_r"] = split
    if k % 2 == 0 and split is not None and split > -1 + 1e-12:
        out["spearman_brown"] = 2 * split / (1 + split)
    _structure(x, corr, out)
    return out


def _agreement_matrices(tokens):
    k = tokens.shape[1]
    counts = (tokens > 0).astype(np.int32)
    compared = counts @ counts.T
    same = ((tokens[:, None, :] == tokens[None, :, :]) & (tokens[:, None, :] != 0)).sum(axis=2)
    return k, compared, same


def _shared(matrices, ids, tokens, closed_items):
    """Equal-weight distribution over unordered pairs sharing enough closed items."""
    k, compared, same = matrices
    minimum = max(5, (3 * k + 4) // 5)  # ceiling of 60% of all closed items
    eligible = np.triu(compared >= minimum, 1)
    common = compared[eligible]
    matches = same[eligible]
    out = dict(items=k, possible=_pair_count(len(compared)), minimum_comparable=minimum,
               minimum_coverage=0.6, eligible=int(common.size), median=None, p95=None,
               maximum=None, ge80=0, exact=0, pairs=[], limit=_MAX_PAIRS, minimum_other=5,
               concentrated_items=[it["id"] for it in closed_items if it["concentration"]["high"]])
    if common.size:
        fractions = matches / common
        median, p95 = np.quantile(fractions, [.5, .95], method="linear")
        out.update(median=float(median), p95=float(p95), maximum=float(fractions.max()),
                   ge80=int((5 * matches >= 4 * common).sum()), exact=int((matches == common).sum()))
        # The threshold is applied to all shared closed items. Keeping the
        # original pairs fixed lets a reviewer see the contribution of the
        # common modes without relabelling or changing any response.
        high = np.array([it["concentration"]["high"] for it in closed_items], dtype=bool)
        candidates = np.argwhere(eligible & (5 * same >= 4 * compared)).tolist()
        canonical = [(i, j) if ids[i] < ids[j] else (j, i) for i, j in candidates]
        canonical.sort(key=lambda ij: (-same[ij] / compared[ij], -compared[ij], ids[ij[0]], ids[ij[1]]))
        for i, j in canonical[:_MAX_PAIRS]:
            together = high & (tokens[i] != 0) & (tokens[j] != 0)
            high_compared = int(together.sum())
            high_matched = int((together & (tokens[i] == tokens[j])).sum())
            full_n, full_m = int(compared[i, j]), int(same[i, j])
            other_n, other_m = full_n - high_compared, full_m - high_matched
            out["pairs"].append(dict(a=ids[i], b=ids[j], matched=full_m, compared=full_n,
                                     fraction=full_m / full_n, concentrated_matched=high_matched,
                                     concentrated_compared=high_compared, other_matched=other_m,
                                     other_compared=other_n, other_fraction=(
                                         other_m / other_n if other_n >= out["minimum_other"] else None)))
    return out


def _similarity(matrices, ids, closed=False):
    k, compared, same = matrices
    n = len(ids)
    # The denominator stays at k, so missing data can never manufacture
    # agreement. Exact matches require every item to have a substantive answer.
    exact = np.triu(same == k, 1)
    minimum, percent = (5, 80) if closed else (10, 90)
    eligible = np.triu((same < k) & (compared >= minimum), 1)
    near = eligible & (same * 100 >= percent * k)
    candidates = np.argwhere(exact | near)
    ordered = sorted(candidates.tolist(), key=lambda p: (-same[tuple(p)], -compared[tuple(p)], p))
    return {"possible": _pair_count(n), "exact": int(exact.sum()), "near": int(near.sum()),
            "exact_eligible": int(np.triu(compared == k, 1).sum()), "near_eligible": int(eligible.sum()),
            "minimum_comparable": minimum, "minimum_percent": percent,
            "limit": _MAX_PAIRS, "items": k,
            "pairs": [{"a": ids[i], "b": ids[j], "matched": int(same[i, j]),
                       "compared": int(compared[i, j]), "exact": bool(exact[i, j])}
                      for i, j in ordered[:_MAX_PAIRS]]}


def _present(questions, items, scales, similarity, n, t):
    sections = []
    notes = [
        t("Synthetic questionnaire rehearsal. These responses describe fictional scenarios, "
          "not human participants. They cannot establish reliability, validity or population estimates.",
          "合成问卷预试。回答来自虚构情境，不是人类参与者的实测数据，不能据此认定真实信效度或推断人群分布。"),
        t(f"{n} distinct profiles returned answers to a form with {len(items)} items. Each profile counts once, "
          "without sampling weights. Check the run log for profiles without a returned form.",
          f"本表含 {len(items)} 道题，收到 {n} 个不同角色的模拟答卷。每个角色只计一次，不使用抽样权重。"
          "未返回答卷的角色请另查运行记录。"),
    ]

    def table(title, note, columns, rows):
        if rows:
            sections.append(dict(title=title, note=note, columns=columns, rows=rows))

    concentrated = [it["id"] for it in items if it["concentration"]["high"]
                    or it["concentration"]["frequent_options"]]
    if concentrated:
        notes.append(t("Check response concentration and the range of choices on ",
                       "请核查下列题目的回答集中度与选项覆盖范围。")
                     + ", ".join(concentrated[:15]) + (" …" if len(concentrated) > 15 else ""))
    if any(it["invalid"] for it in items):
        notes.append(t("Some selections do not match the response options. Check the item labels before scoring.",
                       "部分回答与选项不匹配，请在解释得分前核对选项。"))
    if any(it["nonresponse"] for it in items):
        notes.append(t("Explicit refusals, skips and nonapplicable responses remain visible as selections. "
                       "They do not contribute to scores or response agreement.",
                       "明确拒答、跳过和不适用的选择保留在应答记录中，不计入得分或角色间回答一致性。"))
    table(t("Item coverage and score extremes", "题目应答情况与极端得分"),
          t("Valid counts include explicit opt-outs. Blanks use all returned forms as denominator. Invalid "
            "selections are separate. Floor and ceiling use scored answers after any reversal. A dash means "
            "unavailable or inapplicable.",
            "有效回答包含明确选择拒答等选项。空白率以全部返回的答卷为分母，不符选项的回答单列。"
            "最低分和最高分比例以反向计分处理后可计分的回答为分母。破折号表示无法计算或不适用。"),
          t(["Item", "Question", "Valid / forms", "Blank", "Invalid n", "Opt-out / NA n", "Scored n", "Floor", "Ceiling"],
            ["题号", "问题", "有效 / 返回", "空白率", "无效数", "拒答等", "计分数", "最低分占比", "最高分占比"]),
          [[it["id"], q.get("text", "")[:240] + ("…" if len(q.get("text", "")) > 240 else ""),
            f'{it["valid"]} / {n}', _pct(it["missing_rate"]), it["invalid"], it["nonresponse"],
            it["scored"] if it["type"] == "scale" else "—", _pct(it["floor"]), _pct(it["ceiling"])]
           for q, it in zip(questions, items)])
    table(t("Selections and score keys", "选项分布与计分规则"),
          t("Share among valid answers to each item. Multiple selections count once per option and can sum to "
            "more than 100%. Scales use positions starting at 1 in the listed order, reversed where specified. "
            "Open responses have no category distribution.",
            "各选项比例以本题有效回答数为分母。多选题每个选项在同一答卷中只计一次，比例合计可超过 100%。"
            "量表按选项顺序从 1 开始计分，指定反向题按相反顺序计分。开放回答不列选项频数。"),
          t(["Item", "Option", "Count", "Valid n", "Share", "Score", "Reverse key"],
            ["题号", "选项", "选择数", "有效数", "比例", "分值", "反向计分"]),
          [[it["id"], opt["label"], opt["count"], it["valid"], _pct(opt["fraction"]),
            opt["score"] if opt["score"] is not None else "—",
            (t("Yes", "是") if it["reverse"] else t("No", "否")) if it["type"] == "scale" else "—"]
           for it in items for opt in it["options"]])
    table(t("Concentration by item", "逐题集中度"),
          t("Use answers after removing blanks, invalid entries and explicit opt-outs. Count categories, "
            "whole multiple-choice sets or normalized texts. Flag a mode or individual multi-select option "
            "at ≥80% with at least five answers. Option positions start at 1. Review flags describe observed "
            "patterns and do not alter scoring.",
            "剔除空白、无效和明确拒答等回答，按选项、完整多选组合或规范化文本计数。至少有 5 份可比回答时，"
            "相同回答或多选题中某一选项占比达到 80% 即提示复核。选项序号从 1 开始。提示不影响计分。"),
          t(["Item", "Comparable n", "Distinct", "Mode n", "Mode share", "High mode", "Frequent options (position × n)"],
            ["题号", "可比回答数", "不同回答数", "最多同答数", "最多同答占比", "同答集中", "高频多选项（序号 × 次数）"]),
          [[it["id"], c["n"], c["distinct"], c["mode_count"], _pct(c["fraction"]),
            "—" if c["n"] < 5 else (t("Review", "复核") if c["high"] else t("No", "否")),
            ", ".join(f'{o["position"]} × {o["count"]}' for o in c["frequent_options"]) or "—"]
           for it in items for c in [it["concentration"]]])
    if scales:
        notes.append(t("Only items marked as scales enter consistency checks. Check construct assignments and "
                       "reverse keys. Unassigned items form one provisional group. Calculations use complete forms "
                       "within each group and require at least three such forms and two items.",
                       "一致性检查仅使用标为量表的题目。请核对构念分组和反向计分。未指定构念的量表题暂合为一组。"
                       "每组分别使用该组全部题目均可计分的答卷，至少需要 3 份完整答卷和 2 道题。"))
        if any(it["type"] == "scale" and sum(v["score"] is not None for v in it["options"]) < 2
               for it in items):
            notes.append(t("A scale has fewer than two scorable choices. Check its list of options.",
                           "有量表题的可计分选项不足两项，请核查选项列表。"))
        if any(sc["constant"] for sc in scales):
            notes.append(t("One or more items are constant among complete forms. Raw α can still be defined, "
                           "but standardized α and structure screens require variation in every item.",
                           "部分题目在完整答卷中得分恒定。原始 α 仍可能有定义，标准化 α 和结构检查则要求各题得分均有变异。"))
        if any(d["item_rest"] is not None and d["item_rest"] < 0 for sc in scales for d in sc["diagnostics"]):
            notes.append(t("Negative item–rest correlations warrant checking score direction, wording and grouping.",
                           "存在负的校正题总相关，请检查计分方向、题意和分组。"))
    else:
        notes.append(t("No scale items were specified. Review coverage and option use before defining a scale.",
                       "未指定量表题。可先检查应答情况和选项分布，再确定是否需要设置量表。"))
    default_group = t("Unassigned (provisional)", "未分组（暂合并）")

    def group(sc):
        return sc["construct"] or default_group

    table(t("Consistency within each proposed construct", "拟测构念的组内一致性"),
          t("Raw α uses the item covariance matrix and standardized α the Pearson correlation matrix. "
            "Split r correlates sums of odd and even positions within the group. Spearman–Brown uses "
            "2r/(1+r) for equal-length halves under the parallel-halves assumption. Negative values are retained.",
            "原始 α 按题目协方差矩阵计算，标准化 α 按 Pearson 相关矩阵计算。分半相关为组内奇数位与偶数位题目"
            "总分之间的相关。等长且假设平行的两半按 2r/(1+r) 计算 Spearman–Brown 系数。负值照实保留。"),
          t(["Construct", "Items", "Complete / forms", "Raw α", "Std. α", "Split r", "Spearman–Brown"],
            ["构念", "题数", "完整 / 返回", "原始 α", "标准化 α", "分半相关", "Spearman–Brown"]),
          [[group(sc), len(sc["items"]), f'{sc["n"]} / {n}', _fmt(sc["alpha"]),
            _fmt(sc["alpha_standardized"]), _fmt(sc["split_r"]), _fmt(sc["spearman_brown"])]
           for sc in scales])
    table(t("Item diagnostics", "逐题检查"),
          t("Each item is correlated with the sum of the other items. Recalculation without an item uses the "
            "same complete forms. Review the content before changing or deleting an item.",
            "将每道题得分与其余各题总分求相关。删除该题后的原始 α 使用同一批完整答卷。修改或删除题目前请审阅题意。"),
          t(["Construct", "Item", "Complete n", "Item–rest r", "α if removed", "Constant score"],
            ["构念", "题号", "完整数", "校正题总相关", "删题后 α", "恒定得分"]),
          [[group(sc), d["id"], sc["n"], _fmt(d["item_rest"]), _fmt(d["alpha_deleted"]),
            "—" if sc["status"] == "insufficient" else (t("Yes", "是") if d["id"] in sc["constant"] else t("No", "否"))]
           for sc in scales for d in sc["diagnostics"]])
    status = {
        "insufficient": t("Too few items or complete forms", "题目或完整答卷不足"),
        "small": t("Below structural screening minimum", "未达到结构检查所需的最低数量"),
        "constant": t("Constant item", "存在得分恒定的题目"),
        "singular": t("Singular or nearly singular correlations", "相关矩阵奇异或近似奇异"),
        "wide": t("Parallel analysis limited to 30 items", "平行分析最多支持 30 道题"),
        "ok": t("Permutation comparison available", "已完成置换比较"),
    }
    table(t("Exploratory structure screen", "探索性结构检查"),
          t("KMO compares squared correlations with squared partial correlations. This screen requires at "
            "least three items, 20 complete forms, more forms than items and a nonsingular correlation matrix. "
            "No estimate of construct validity follows from simulated structure.",
            "KMO 指标比较简单相关与偏相关的平方和。此处至少需要 3 道题、20 份完整答卷，答卷数须多于题数，"
            "相关矩阵须非奇异。模拟数据的结构不能作为构念效度的证据。"),
          t(["Construct", "KMO", "Leading components", "Status"], ["构念", "KMO", "连续超阈主成分数", "状态"]),
          [[group(sc), _fmt(sc["kmo"]), sc["parallel"]["leading"] if sc["parallel"] is not None else "—",
            status[sc["status"]]] for sc in scales])
    table(t("Principal component parallel analysis", "主成分平行分析"),
          t("Compare Pearson correlation eigenvalues with the 190th ordered value from 199 independent "
            "within-item permutations (PCG64 seed 3719). Count leading components only until the first "
            "non-exceedance. This is an exploratory comparison.",
            "将 Pearson 相关矩阵的各阶特征值分别与 199 次题内独立置换后该阶特征值从小到大排列的第 190 个值"
            "比较（PCG64 种子 3719）。从第一主成分开始，首次未超过阈值时停止计数。此项比较仅用于探索。"),
          t(["Construct", "Component", "Observed", "Permutation cutoff"], ["构念", "主成分", "观察特征值", "置换阈值"]),
          [[group(sc), j + 1, _fmt(x), _fmt(sc["parallel"]["threshold"][j])]
           for sc in scales if sc["parallel"] for j, x in enumerate(sc["parallel"]["observed"])])
    s = similarity

    def complete_note(screen, scope):
        if not screen["exact_eligible"]:
            return scope + t("No pair answered every item substantively. Full agreement cannot be assessed.",
                             "没有双方逐题均有效作答的角色对，无法判断全题一致性。")
        return scope + t(f'{screen["exact"]} of {screen["exact_eligible"]} fully comparable pairs agreed throughout.',
                         f'双方逐题均有效作答的 {screen["exact_eligible"]} 对中，有 {screen["exact"]} 对全部相同。')

    pair_counts = complete_note(s, t(f'Whole form, {s["possible"]} pairs. ', f'整卷共检查 {s["possible"]} 对角色。'))
    if s["near_eligible"]:
        pair_counts += t(f' Of {s["near_eligible"]} other eligible pairs, {s["near"]} were near matches.',
                         f'其他达到可比题数要求的 {s["near_eligible"]} 对中，高度相似的有 {s["near"]} 对。')
    pair_counts += t(f' Showing {len(s["pairs"])} pairs, ordered by the number of matching items.',
                     f'按相同题目数降序列出 {len(s["pairs"])} 对。')
    rule = t("A near match needs at least 10 comparable items and matching answers on ≥90% of all items. "
             "Blank, invalid and explicit opt-out answers never count as matches. Similar answers are left unchanged.",
             "高度相似须至少有 10 道可比题，且回答相同的题目占全部题目的 90% 及以上。"
             "空白、无效及明确拒答等回答不计为相同。保留原始模拟回答，不强制造成差异。")
    notes.append(pair_counts + " " + rule)
    table(t("Review similar response patterns", "复核相似作答"),
          t("Exact category sets for multiple choice and identical trimmed text are matched. "
            "Common experiences and restricted options can also lead to similar answers.",
            "多选题按选项集合比较，文本去除首尾空白后逐字比较。共同经历及有限的选项也可能造成相似回答。"),
          t(["Profile A", "Profile B", "Matched / all", "Comparable", "Pattern"],
            ["角色 A", "角色 B", "相同 / 全部", "可比题数", "模式"]),
          [[p["a"], p["b"], f'{p["matched"]} / {s["items"]}', p["compared"],
            t("Identical", "完全相同") if p["exact"] else t("Near", "高度相似")] for p in s["pairs"]])
    closed = s["closed"]
    if closed:
        note = complete_note(closed, t(f'{closed["items"]} closed items. ', f'共 {closed["items"]} 道封闭题。'))
        if closed["near_eligible"]:
            note += t(f' Of {closed["near_eligible"]} other eligible pairs, {closed["near"]} matched '
                      'on ≥80% of all closed items.',
                      f'其他达到可比题数要求的 {closed["near_eligible"]} 对中，有 {closed["near"]} 对'
                      '相同回答占全部封闭题的 80% 及以上。')
        sh = s["shared"]
        if sh["eligible"]:
            note += t(f' On jointly answered items, {sh["eligible"]} pairs qualified and the median '
                      f'agreement was {_pct(sh["median"])}.',
                      f'按共同有效封闭题比较时，符合条件的有 {sh["eligible"]} 对，重合率中位数为 {_pct(sh["median"])}。')
        else:
            note += t(' No pair met the joint coverage threshold. Agreement on shared items is unavailable.',
                      '没有达到共同覆盖门槛的角色对，无法计算共同有效题重合率。')
        notes.append(note)
        table(t("Agreement on jointly answered closed items", "共同有效封闭题的重合率"),
              t("For each pair, divide matching answers by closed items with substantive answers from both "
                "profiles. Require ≥5 items and ≥60% of all closed items. Exclude skips, invalid entries and "
                "opt-outs on either side. Compare entire multi-select sets. Pairs receive equal weight. "
                "Quantiles use linear interpolation. The ≥80% count includes 100% matches. Agreement on "
                "shared items need not extend to the entire form.",
                "每对角色以双方均有效作答的封闭题数为分母，相同回答的题数为分子。至少 5 题且覆盖全部封闭题的 "
                "60% 及以上。任一方跳过、无效、明确拒答或不适用的题不计入，多选按完整选项集合比较。"
                "各对等权，分位数按线性插值计算。≥80% 对数包含 100% 的对数。共同有效题相同不代表整卷相同。"),
              t(["Closed items", "Minimum shared", "Eligible / all pairs", "Median", "95th percentile",
                 "Maximum", "Pairs ≥80%", "Pairs at 100%"],
                ["封闭题数", "最少共同题数", "可比 / 全部角色对", "中位数", "第 95 百分位", "最高值",
                 "≥80% 对数", "100% 对数"]),
              [[sh["items"], sh["minimum_comparable"], f'{sh["eligible"]} / {sh["possible"]}',
                _pct(sh["median"]), _pct(sh["p95"]), _pct(sh["maximum"]),
                sh["ge80"] if sh["eligible"] else "—", sh["exact"] if sh["eligible"] else "—"]])
        table(t("High agreement and item concentration", "高相似角色对与题目集中度"),
              t("Descriptive sensitivity check for pairs with ≥80% agreement on shared closed items. "
                "Each count shows matches / comparable items. Concentrated items have ≥5 substantive "
                "responses and a modal share ≥80% across this batch. Multi-selects use the entire set. "
                "The last column uses the remaining items and requires ≥5 shared responses. "
                "Up to 200 pairs appear in descending order of full agreement. Original answers are retained.",
                "描述性敏感性分析。列出共同有效封闭题重合率达到 80% 的角色对，各栏均为相同数 / 可比数。"
                "集中题指本批次至少 5 份有效作答且最常见回答占比达到 80% 的封闭题，多选按完整集合判断。"
                "末列用其余共同题计算，少于 5 题时标为不足。按全部共同题重合率降序列出前 200 对，原答保留。"),
              t(["Profile A", "Profile B", "All shared", "Agreement", "Concentrated", "Other", "Other agreement"],
                ["角色 A", "角色 B", "全部共同题", "重合率", "集中题", "非集中题", "非集中题重合率"]),
              [[p["a"], p["b"], f'{p["matched"]} / {p["compared"]}', _pct(p["fraction"]),
                f'{p["concentrated_matched"]} / {p["concentrated_compared"]}',
                f'{p["other_matched"]} / {p["other_compared"]}',
                _pct(p["other_fraction"]) if p["other_fraction"] is not None else t("Insufficient", "不足")]
               for p in sh["pairs"]])
        table(t("Agreement on closed items", "封闭题一致性"),
              t("A separate screen uses all non-text items. Exact matches require complete answers. "
                "Other pairs need at least 5 comparable items and agreement on ≥80% of all closed items. "
                "Multi-select sets must match in full. Up to 200 pairs are listed.",
                "单独比较所有非文本题。全部相同须双方均答全。其余角色对须至少有 5 道可比题，且相同回答占全部"
                "封闭题的 80% 及以上。多选须整个选项集合相同。最多列出 200 对。"),
              t(["Profile A", "Profile B", "Matched / closed", "Comparable", "Pattern"],
                ["角色 A", "角色 B", "相同 / 封闭题", "可比题数", "模式"]),
              [[p["a"], p["b"], f'{p["matched"]} / {closed["items"]}', p["compared"],
                t("Identical", "完全相同") if p["exact"] else t("Near", "高度相似")] for p in closed["pairs"]])
    text_items = s["text"]["items"]
    if text_items:
        repeated = sum(r["exact"] + r["near"] > 0 for r in text_items)
        notes.append(t(f'Wording repeats or overlaps on {repeated} of {len(text_items)} open items. '
                       'Review original answers in context. Similar wording can convey opposite meanings.',
                       f'{len(text_items)} 道开放题中有 {repeated} 道出现重复或相近措辞。请结合上下文复核原回答，'
                       '相似措辞也可能传达相反意思。'))
    table(t("Repetition within each open item", "逐题检查开放回答的重复措辞"),
          t("Normalize each answer with Unicode NFKC, case folding and retention of letters and numbers. "
            "Compare all nonempty substantive keys within the item. For different keys of 10–2,000 characters "
            "each, flag a Dice score ≥0.80. Repeated and near pairs are disjoint.",
            "每题分别做 Unicode NFKC 规范化与大小写折叠，保留字母、汉字和数字。按处理后非空且排除拒答等情况的"
            "回答计数。对规范化后不同且双方长度均为 10 至 2,000 字符的回答，Dice 系数达到 0.80 即标记为近似。两类不重复计数。"),
          t(["Item", "Usable n", "Repeated / pairs", "10–2,000 chars n", "Near / eligible pairs"],
            ["题号", "可比回答数", "重复 / 全部可比对", "长度达标数", "近似 / 可比异文对"]),
          [[r["id"], r["n"], f'{r["exact"]} / {r["possible"]}', r["long_n"],
            f'{r["near"]} / {r["near_eligible"]}'] for r in text_items])
    table(t("Open answers to review", "开放回答复核示例"),
          t("One normalized repeat and the closest near pair per item when present. Dice is twice the "
            "shared count of adjacent character pairs divided by both counts combined. Count repeated "
            "character pairs up to their smaller frequency. Look up profile IDs in the answer sheet.",
            "每题各举一对规范化重复和最相近的异文（如有）。Dice 等于相邻双字符的共有次数之和乘以 2，再除以"
            "两份回答的双字符总次数。相同双字符重复出现时按两边较小次数计入共有数。请按角色编号查阅作答明细。"),
          t(["Item", "Profile A", "Profile B", "Pattern", "Shared bigrams", "Total bigrams", "Dice"],
            ["题号", "角色 A", "角色 B", "模式", "共有双字符数", "双字符总数", "Dice"]),
          [[r["id"], e["a"], e["b"], t("Repeat", "重复") if e["exact"] else t("Near", "近似"),
            e.get("shared", "—"), e.get("total", "—"), "—" if e["exact"] else _fmt(e["dice"])]
           for r in text_items for e in r["examples"]])
    notes.append(t("Shared circumstances, short forms or few choices can produce natural agreement. "
                   "These thresholds are review aids. They neither establish scale quality nor trigger changes to answers.",
                   "共同处境、短问卷或选项较少均可带来自然一致。阈值仅提示人工复核，不能据此判定量表质量，也不会更改回答。"))
    return sections, notes


def summarize(data):
    """Return machine-readable diagnostics and bilingual tables for the UI and archive."""
    if not isinstance(data, dict):
        raise ValueError("Expected survey data.")
    zh = data.get("lang") in ("zh", "zh-CN")

    def t(en, cn):
        return cn if zh else en

    questions, responses = _validate(data, t)
    items, groupings, tokens = [], {}, []
    ids = [r["id"] for r in responses]
    closed, repetition = [], []
    for q in questions:
        item, scores, equality, texts = _item(q, responses)
        items.append(item)
        tokens.append(equality)
        if texts is None:
            closed.append(equality)
        else:
            repetition.append(_repetition(q["id"], texts, ids))
        if q["type"] == "scale":
            name = q.get("construct", "").strip()
            groupings.setdefault(name, []).append((q["id"], scores))
    scales = [_scale(name, members) for name, members in groupings.items()]
    whole = _agreement_matrices(np.column_stack(tokens))
    similarity = _similarity(whole, ids)
    if closed:
        closed_tokens = np.column_stack(closed)
        matrices = whole if len(closed) == len(tokens) else _agreement_matrices(closed_tokens)
        similarity["closed"] = _similarity(matrices, ids, closed=True)
        similarity["shared"] = _shared(matrices, ids, closed_tokens, [it for it in items if it["type"] != "text"])
    else:
        similarity["closed"] = similarity["shared"] = None
    similarity["text"] = {"items": repetition, "minimum_length": 10, "maximum_length": 2000,
                          "minimum_dice": 0.8,
                          "normalization": "NFKC, casefold, alphanumeric only",
                          "comparison": "character bigram multiset Dice within items"}
    n = len(responses)
    sections, notes = _present(questions, items, scales, similarity, n, t)
    return {"synthetic": True, "n": n, "items": items, "scales": scales,
            "similarity": similarity, "sections": sections, "notes": notes}
