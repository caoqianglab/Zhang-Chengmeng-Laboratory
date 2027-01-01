"""Descriptive diagnostics for simulated pilots. All processing stays in memory.

Ordinal items use the order of the displayed categories. Every result is
conditional on the selected scenarios and item coding. These statistics are
not estimates of reliability, construct validity or prevalence in people.
"""
from collections import Counter
import math
import re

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
    for index, row in enumerate(responses):
        values = _decode(row["answers"].get(key), kind, allowed)
        if values is None:
            invalid += 1
        elif not values:
            blank += 1
        else:
            if options:
                counts.update(values)
            if any(_excluded(v) for v in values):
                nonresponse += 1
                continue
            # Free-text content is used only for equality, never put in the summary.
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
    return record, scores, tokens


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


def _similarity(tokens, ids):
    n, k = tokens.shape
    counts = (tokens > 0).astype(np.int32)
    compared = counts @ counts.T
    same = ((tokens[:, None, :] == tokens[None, :, :]) & (tokens[:, None, :] != 0)).sum(axis=2)
    # The denominator stays at k, so missing data can never manufacture
    # agreement. Exact matches require every item to have a substantive answer.
    exact = np.triu(same == k, 1)
    near = np.triu((same < k) & (same * 10 >= 9 * k) & (compared >= 10), 1)
    candidates = np.argwhere(exact | near)
    ordered = sorted(candidates.tolist(), key=lambda p: (-same[tuple(p)], -compared[tuple(p)], p))
    return {"possible": n * (n - 1) // 2, "exact": int(exact.sum()), "near": int(near.sum()),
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

    concentrated = [it["id"] for it in items
                    if it["type"] in ("single", "scale") and it["valid"] >= 2
                    and any(v["count"] == it["valid"] for v in it["options"])]
    if concentrated:
        notes.append(t("Every valid response selected the same category. Review category wording and skip logic for ",
                       "下列题目的有效回答全部选择了同一选项，请复核选项表述和跳题逻辑：")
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
    pair_counts = t(
        f"{s['possible']} profile pairs examined. {s['exact']} matched on every item and {s['near']} were "
        f"near matches. Showing {len(s['pairs'])} pairs, ordered by the number of matching items.",
        f"共检查 {s['possible']} 对角色，全部题目回答相同的有 {s['exact']} 对，高度相似的有 {s['near']} 对。"
        f"按相同题目数降序列出 {len(s['pairs'])} 对。")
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
    for q in questions:
        item, scores, equality = _item(q, responses)
        items.append(item)
        tokens.append(equality)
        if q["type"] == "scale":
            name = q.get("construct", "").strip()
            groupings.setdefault(name, []).append((q["id"], scores))
    scales = [_scale(name, members) for name, members in groupings.items()]
    similarity = _similarity(np.column_stack(tokens), [r["id"] for r in responses])
    n = len(responses)
    sections, notes = _present(questions, items, scales, similarity, n, t)
    return {"synthetic": True, "n": n, "items": items, "scales": scales,
            "similarity": similarity, "sections": sections, "notes": notes}
