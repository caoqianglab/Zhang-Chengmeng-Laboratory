"""Optional model settings for the original methods catalogue.

The default path delegates to the original modules. Reuse the original validators
and suppression rules for every extension, including when the estimand changes.
"""
import csv
import io
import math
import re
from decimal import localcontext
from fractions import Fraction

import numpy as np
from scipy import stats

import methods
from methods import _decimal, fmt, matrix, result
import zh_results


_CONF = ("confidence", "Confidence level (%)", "置信水平（%）", 95., (80., 99.9))
_ORDER = ("order", "Contrast", "对比方向", "ab", [
    ("ab", "A vs B", "A 相对 B"), ("ba", "B vs A", "B 相对 A")])
_ALT = ("alternative", "Alternative hypothesis", "备择假设", "two-sided", [
    ("two-sided", "Two-sided", "双侧"), ("greater", "A > B", "A 大于 B"),
    ("less", "A < B", "A 小于 B")])
OPTIONS = {
    "precision": [_CONF],
    "weights": [("cap", "Upper percentile", "权重上限百分位", 95., (50., 100.)),
                ("floor", "Lower percentile", "权重下限百分位", 0., (0., 49.)), _CONF],
    "agreement": [("coverage", "Agreement coverage (%)", "一致性界限覆盖率（%）", 95., (80., 99.9)),
                  ("difference", "Difference", "差值方向", "ba", [
                      ("ba", "B − A", "B − A"), ("ab", "A − B", "A − B")]), _CONF],
    "equivalence": [("tost_alpha", "One-sided α", "单侧 α", .05, (.00001, .2))],
    "adjust": [("family", "Adjustment set", "校正方法组合", "original", [
        ("original", "BH, Holm and Bonferroni", "BH、Holm 和 Bonferroni"),
        ("extended", "BY, Hochberg and Holm", "BY、Hochberg 和 Holm")])],
    "fisher": [_ALT],
    "mcnemar": [("test", "Test for discordance", "不一致对检验", "exact", [
        ("exact", "Exact, two-sided", "精确双侧"),
        ("increase", "Exact, increase", "精确单侧（增加）"),
        ("decrease", "Exact, decrease", "精确单侧（减少）"),
        ("chi", "Asymptotic χ²", "渐近 χ²"),
        ("corrected", "Continuity-corrected χ²", "连续性校正 χ²")])],
    "prediction_interval": [_CONF, ("quantile", "Reference distribution", "参考分布", "t", [
        ("t", "Student t", "Student t 分布"), ("z", "Normal", "正态分布")])],
    "binary": [_ORDER, ("correction", "Addition per cell if any zero", "出现零格时各格校正量", .5, (.1, 2.)), _CONF],
    "welch": [("variance", "Variance model", "方差模型", "unequal", [
        ("unequal", "Welch", "Welch 异方差"), ("pooled", "Common SD", "合并标准差")]), _CONF],
    "selection": [_ORDER],
    "composition_gap": [_ORDER],
    "mh": [_ORDER],
    "rank_sum": [_ORDER],
    "standardize": [_ORDER, ("target", "Standard population", "标准人群", "supplied", [
        ("supplied", "Supplied weights", "输入权重"), ("a", "Original group A", "原始 A 组"),
        ("b", "Original group B", "原始 B 组"), ("pooled", "Combined sample", "两组合并样本")])],
    "paired_rates": [("direction", "Time contrast", "时间对比方向", "forward", [
        ("forward", "Follow-up − baseline", "随访减基线"),
        ("reverse", "Baseline − follow-up", "基线减随访")])],
    "auc": [("score", "Event direction", "事件方向", "high", [
        ("high", "Higher scores", "较高分值"), ("low", "Lower scores", "较低分值")])],
    "trend": [("alternative", "Alternative hypothesis", "备择假设", "two-sided", [
        ("two-sided", "Two-sided", "双侧"), ("greater", "Increasing", "递增"),
        ("less", "Decreasing", "递减")])],
}


def _p(value):
    return fmt(value) if value >= 1e-300 else "<1e-300"


def _local(key, output, zh):
    return zh_results.localize("methods/"+key, output) if zh else output


def _csv(rows):
    buffer = io.StringIO(newline="")
    csv.writer(buffer).writerows(rows)
    return buffer.getvalue()


def _numbers(values):
    return [fmt(v) for v in values]


def apply(key, d, opts, zh=False):
    """Accept options already validated and populated by toolkit_common.controls."""
    if all(opts.get(k, default) == default for k, _, _, default, _ in OPTIONS.get(key, ())):
        return None
    original = methods.handle(key, d)
    o = opts
    text = d.get("text", "")
    def t(en, cn):
        return cn if zh else en
    level = o.get("confidence", 95.)
    tail = (100 - level) / 200
    z = stats.norm.isf(tail)
    ci = f"{level:g}%"
    low, high = t(ci+" low", ci+" 下限"), t(ci+" high", ci+" 上限")

    if key == "precision":
        p, margin, deff, loss = (float(d[k]) for k in ("proportion", "margin", "design_effect", "loss"))
        factor = z*z*deff/margin**2
        n = math.ceil(factor*p*(1-p))
        invitations = math.ceil(n / (1-Fraction(str(loss))))
        return result(t("Survey precision", "调查精度"),
                      t(f"Normal approximation at {ci} confidence. Expected proportion {p}, half-width {margin}, design effect {deff}, nonresponse {loss:.1%}.",
                        f"正态近似，置信水平 {ci}，预计比例 {p}，半宽 {margin}，设计效应 {deff}，无应答率 {loss:.1%}。"),
                      t(["Completed", "Invite", "Completed for p = 0.5"], ["完成数", "邀请数", "p = 0.5 时完成数"]),
                      [[n, invitations, math.ceil(.25*factor)]],
                      t("Allow for rare responses and subgroup analyses at the design stage.",
                        "设计阶段请为低频应答和亚组分析预留样本。"))

    if key == "weights":
        y, w = matrix(text, 2).T
        # Centre at the original decimal rather than a rounded double.
        anchor = 0.
        if np.ptp(y) < abs(y[0])*.25:
            raw = matrix(text, 2, numeric=False)
            anchor = y[0]
            with localcontext() as ctx:
                ctx.prec = 160
                start = _decimal(raw[0][0])
                y = np.array([float(_decimal(v)-start) for v, _ in raw])
        lower, upper = np.quantile(w, [o["floor"]/100, o["cap"]/100])
        def summarize(label, wt):
            p = wt/wt.sum()
            centre = math.fsum(y*p)
            se = math.sqrt(len(p)/(len(p)-1))*math.hypot(*(p*(y-centre)))
            mean = centre+anchor
            return [label, *_numbers([mean, 1/(p@p), se, mean-z*se, mean+z*se])]
        return result(t("Weight sensitivity", "权重敏感性分析"),
                      t(f"Linear sample quantiles P{o['floor']:g} and P{o['cap']:g} cap weights at [{fmt(lower)}, {fmt(upper)}].",
                        f"按线性插值样本百分位 P{o['floor']:g} 和 P{o['cap']:g}，将权重限制在 [{fmt(lower)}, {fmt(upper)}]。"),
                      [*t(["Weights", "Mean", "Effective n", "SE"], ["权重", "均值", "有效样本量", "标准误"]), low, high],
                      [summarize(t("Equal", "等权"), np.ones_like(w)), summarize(t("Supplied", "输入"), w),
                       summarize(t("Capped", "缩尾"), np.clip(w, lower, upper))],
                      t("Kish effective sample size and linearized SE assume independent rows and fixed weights.",
                        "报告 Kish 有效样本量与线性化标准误，假定各行独立且权重固定。"))

    if key == "agreement":
        sign = 1 if o["difference"] == "ba" else -1
        label = "B − A" if sign == 1 else "A − B"
        with localcontext() as ctx:
            ctx.prec = 160
            diffs = [float(_decimal(b)-_decimal(a))*sign for a, b in matrix(text, 2, numeric=False)]
        n = len(diffs)
        centre = math.fsum(diffs)/n
        shifted = [v-diffs[0] for v in diffs]
        mid = math.fsum(shifted)/n
        sd = math.hypot(*(v-mid for v in shifted))/math.sqrt(n-1)
        width = stats.t.isf(tail, n-1)*sd/math.sqrt(n)
        lim = stats.norm.isf((100-o["coverage"])/200)*sd
        return result(t("Measurement agreement", "测量一致性"),
                      t(f"Bland–Altman differences {label} for {n} pairs. Mean t interval and {o['coverage']:g}% normal limits of agreement.",
                        f"共 {n} 对测量值，Bland–Altman 差值 {label}。报告均值的 t 区间和 {o['coverage']:g}% 正态一致性界限。"),
                      [t("Mean bias", "平均偏差"), low, high, t("Lower LoA", "一致性下限"), t("Upper LoA", "一致性上限")],
                      [_numbers([centre, centre-width, centre+width, centre-lim, centre+lim])],
                      t("Check approximate normality and constant variance of paired differences.",
                        "请检查配对差值的正态性和方差齐性。"))

    if key == "equivalence":
        est, se, df, margin = (float(d[k]) for k in ("estimate", "se", "df", "margin"))
        alpha = o["tost_alpha"]
        width = stats.t.isf(alpha, df)*se
        left, right = stats.t.sf((est+margin)/se, df), stats.t.cdf((est-margin)/se, df)
        pct = f"{100*(1-2*alpha):g}%"
        return result(t("Equivalence test", "等效性检验"),
                      t(f"Two one-sided t tests, α = {alpha:g} each. Estimate {est}, SE {se}, df {df}, margin ±{margin}.",
                        f"双单侧 t 检验，单侧 α = {alpha:g}，估计值 {est}，标准误 {se}，自由度 {df}，界值 ±{margin}。"),
                      t([pct+" low", pct+" high", "Lower p", "Upper p", "TOST p"],
                        [pct+" 下限", pct+" 上限", "下界 p", "上界 p", "TOST p"]),
                      [[fmt(est-width), fmt(est+width), _p(left), _p(right), _p(max(left, right))]],
                      t("Both one-sided tests must reject at the specified level for equivalence.",
                        "两项单侧检验均达到指定显著性水平时才支持等效。"))

    if key == "adjust":
        p = matrix(text, 1)[:, 0]
        n = len(p)
        order = np.argsort(p)
        k = np.arange(1, n+1)
        sorted_p = p[order]
        def restore(v):
            return np.minimum(v[order.argsort()], 1.)
        by = restore(np.minimum.accumulate((sorted_p*n*np.sum(1/k)/k)[::-1])[::-1])
        scaled = sorted_p*(n-k+1)
        hoch = restore(np.minimum.accumulate(scaled[::-1])[::-1])
        holm = restore(np.maximum.accumulate(scaled))
        return result(t("Multiple comparisons", "多重比较"),
                      t(f"{n} tests in one family. Benjamini–Yekutieli, Hochberg and Holm in input order.",
                        f"同一检验族包含 {n} 个假设，依输入顺序报告 Benjamini–Yekutieli、Hochberg 和 Holm 校正。"),
                      [t("Test", "检验"), t("Raw p", "原始 p"), "BY", "Hochberg", "Holm"],
                      [[i, *_numbers(row)] for i, row in enumerate(zip(p, by, hoch, holm), 1)],
                      t("BY controls FDR under arbitrary dependence. Holm controls family-wise error under arbitrary dependence. Hochberg requires independence or suitable positive dependence.",
                        "任意依赖结构下 BY 控制错误发现率，Holm 控制族错误率。Hochberg 要求独立或适当的正依赖。"))

    if key == "mcnemar":
        _, ny, yn, _ = map(int, matrix(text, 4)[0])
        n = ny+yn
        test = o["test"]
        if test in ("increase", "decrease"):
            direction = "greater" if test == "increase" else "less"
            p = stats.binomtest(ny, n, .5, alternative=direction).pvalue if n else 1.
            label = t("Exact increase", "精确单侧（增加）") if test == "increase" else t("Exact decrease", "精确单侧（减少）")
        else:
            if n < 10:
                raise ValueError(t("Use an exact test for fewer than ten discordant pairs.",
                                   "不一致对少于 10 对，请使用精确检验。"))
            corrected = test == "corrected"
            chi = max(0, abs(ny-yn)-int(corrected))**2/n
            p = stats.chi2.sf(chi, 1)
            label = t("Corrected χ²", "连续性校正 χ²") if corrected else t("Asymptotic χ²", "渐近 χ²")
        out = _local(key, original, zh)
        out["table"].append([label+" p", _p(p)])
        out["method"] = label + t(" with exact two-sided reference. ", "，另列精确双侧结果供参照。") + out["method"]
        return out

    if key in ("trend", "fisher"):
        greater = o["alternative"] == "greater"
        if key == "fisher":
            (a, n), (b, m) = [[int(v) for v in row] for row in matrix(text, 2)]
            p = stats.fisher_exact([[a, n-a], [b, m-b]], alternative=o["alternative"]).pvalue
            label = "Fisher (A > B)" if greater else "Fisher (A < B)"
        else:
            rows = [[int(v) for v in row] for row in matrix(text, 2)]
            n = sum(tot for _, tot in rows)
            y = sum(evt for evt, _ in rows)
            s = sum(i*tot for i, (_, tot) in enumerate(rows))
            sy = sum(i*evt for i, (evt, _) in enumerate(rows))
            s2 = sum(i*i*tot for i, (_, tot) in enumerate(rows))
            score = (sy*n-y*s)/math.sqrt(y*(n-y)*(s2*n-s*s)/(n-1))
            p = stats.norm.sf(score if greater else -score)
            label = t("Increasing", "递增") if greater else t("Decreasing", "递减")
        out = _local(key, original, zh)
        out["table"][0][-1] = "p"
        out["table"].insert(1, [label, "—", "—", "—", _p(p)])
        out["method"] = label + t(" is one-sided. Other p-values are two-sided. ", "为单侧检验，其余 p 值为双侧。") + out["method"]
        return out

    if key == "prediction_interval":
        rows = []
        use_t = o["quantile"] == "t"
        for i, (mu, se, tau, k) in enumerate(matrix(text, 4), 1):
            mean = (stats.t.isf(tail, k-1) if use_t else z)*se
            pred = (stats.t.isf(tail, k-2) if use_t else z)*math.hypot(tau, se)
            if abs(mu)+max(mean, pred) > 700:
                raise ValueError(t("The interval exceeds the ratio scale. Check the log parameters.",
                                   "区间超出比值尺度可表示的范围，请核对对数尺度参数。"))
            rows.append([i, int(k), fmt(tau), *_numbers(map(math.exp, [mu, mu-mean, mu+mean, mu-pred, mu+pred]))])
        distribution = t("Student t (k − 1 mean, k − 2 prediction)", "Student t 分布（均值 k − 1，预测 k − 2 自由度）") if use_t else t("Normal", "正态分布")
        return result(t("Prediction intervals for ratios", "比值的预测区间"),
                      f"{distribution} · {ci} · "+t("Log-scale mean SE and prediction SD √(SE² + τ²).",
                                                     "对数尺度上均值使用标准误，预测标准差为 √(SE² + τ²)。"),
                      t(["Scenario", "Studies", "τ", "Ratio", "Mean low", "Mean high", "PI low", "PI high"],
                        ["情景", "研究数", "τ", "比值", "均值下限", "均值上限", "预测下限", "预测上限"]), rows,
                      t("Prediction concerns the true effect in a comparable setting. A normal approximation can underestimate uncertainty with few studies.",
                        "预测对象为相似场景中的真实效应。研究数量较少时，正态近似可能低估不确定性。"))

    if key == "welch":
        (a, sa, n), (b, sb, m) = matrix(text, 3)
        raw = matrix(text, 3, numeric=False)
        with localcontext() as ctx:
            ctx.prec = 160
            delta = float(_decimal(raw[0][0])-_decimal(raw[1][0]))
        if o["variance"] == "pooled":
            df = n+m-2
            pooled = ((n-1)*sa**2+(m-1)*sb**2)/df
            se = math.sqrt(pooled*(1/n+1/m))
            model = t("Pooled variance", "合并方差")
        else:
            va, vb = sa**2/n, sb**2/m
            se = math.sqrt(va+vb)
            df = 1/((va/(va+vb))**2/(n-1)+(vb/(va+vb))**2/(m-1))
            model = t("Welch unequal variances", "Welch 异方差")
        width = stats.t.isf(tail, df)*se
        score = delta/se
        return result(t("Independent means", "独立样本均值"),
                      model + t(f". Group sizes {int(n)} and {int(m)}. Two-sided t test.",
                                f"，两组样本量分别为 {int(n)} 和 {int(m)}。双侧 t 检验。"),
                      ["A − B", t("SE", "标准误"), low, high, "t", t("df", "自由度"), "p"],
                      [[*_numbers([delta, se, delta-width, delta+width, score, df]), _p(2*stats.t.sf(abs(score), df))]],
                      t("Choose the pooled model only if a common population variance is justified.",
                        "有充分依据假定两总体方差相等时才使用合并方差。"))

    if key == "binary":
        a, n, b, m = (int(_decimal(d[k])) for k in ("events_a", "total_a", "events_b", "total_b"))
        first, second = "A", "B"
        if o["order"] == "ba":
            a, n, b, m = b, m, a, n
            first, second = "B", "A"
        corr = o["correction"] if min(a, n-a, b, m-b) == 0 else 0.
        aa, ab, ba, bb = a+corr, n-a+corr, b+corr, m-b+corr
        def wilson(p, total):
            mid = (p+z*z/(2*total))/(1+z*z/total)
            half = z*math.sqrt(p*(1-p)/total+z*z/(4*total*total))/(1+z*z/total)
            return mid-half, mid+half
        p, q = a/n, b/m
        l1, h1 = wilson(p, n)
        l2, h2 = wilson(q, m)
        diff = (a*m-b*n)/(n*m)
        def ratio(label, value, se):
            return [label, *_numbers([value, value*math.exp(-z*se), value*math.exp(z*se)])]
        return result(t("Two-group effects", "两组效应"),
                      t(f"{first} vs {second}. Newcombe difference and log-scale ratio intervals. Ratio correction per cell = {corr:g}.",
                        f"{first} 相对 {second}。采用 Newcombe 风险差区间和对数尺度比值区间，比值计算每格校正量为 {corr:g}。"),
                      [t("Measure", "指标"), t("Estimate", "估计值"), low, high],
                      [[t("Risk difference ", "风险差 ")+first+" − "+second,
                        *_numbers([diff, diff-math.hypot(p-l1, h2-q), diff+math.hypot(h1-p, q-l2)])],
                       ratio(t("Risk ratio", "风险比"), aa/(aa+ab)/(ba/(ba+bb)),
                             math.sqrt(ab/aa/(aa+ab)+bb/ba/(ba+bb))),
                       ratio(t("Odds ratio", "比值比"), aa*bb/ab/ba, math.sqrt(1/aa+1/ab+1/ba+1/bb))],
                      t("Use independent groups and a common outcome definition. Check sparse cells before sharing.",
                        "适用于结局定义一致的独立两组。分享前请核查稀疏单元格。"))

    # Reuse the original estimators with explicit, reversible changes to the
    # design. Preserve the original decimal tokens to avoid creating new ties.
    raw = matrix(text, numeric=False)
    notes = []
    if key == "standardize" and o["target"] != "supplied":
        target = o["target"]
        for row in raw:
            n, m = int(_decimal(row[1])), int(_decimal(row[3]))
            row[4] = str({"a": n, "b": m, "pooled": n+m}[target])
        label = {"a": t("original A", "输入 A 组"), "b": t("original B", "输入 B 组"),
                 "pooled": t("combined sample", "两组合并样本")}[target]
        notes.append(t(f"Target weights use stratum totals from {label}, treated as fixed.",
                       f"使用{label}的各层人数作为标准权重，按固定权重处理。"))
    if key == "auc":
        raw = [[a, str(_decimal(v).copy_negate())] for a, v in raw]

    if key == "paired_rates":
        raw = [[a, c, b, d2] for a, b, c, d2 in raw]

    if o.get("order") == "ba":
        if key == "selection":
            raw.reverse()
        elif key == "rank_sum":
            raw = [["B" if group.upper() == "A" else "A", v] for group, v in raw]
        else:
            raw = [row[2:4]+row[:2]+row[4:] for row in raw]

    output = _local(key, methods.handle(key, dict(d, text=_csv(raw))), zh)
    if o.get("order") == "ba":
        # Retain original group names in the report, including every table
        # heading and decision row. Do not relabel an English indefinite article.
        def swap(value):
            if not isinstance(value, str):
                return value
            return re.sub(r"(?<![A-Za-z])[AB](?![A-Za-z])",
                          lambda match: "A" if match[0] == "B" else "B", value)
        output["method"] = swap(output["method"])
        output["table"] = [[swap(cell) for cell in row] for row in output["table"]]
        if key == "rank_sum":
            output["note"] = output["note"].replace("values in A.", "values in B.").replace(
                "表示 A 组", "表示 B 组")
    elif key == "auc":
        output["method"] = output["method"].replace("Higher scores", "Lower scores").replace(
            "得分越高", "得分越低")
    elif key == "paired_rates":
        table = output["table"]
        table[1][0], table[2][0] = table[2][0], table[1][0]
        table[3][0] = t("Baseline − follow-up", "基线减随访")
        output["note"] = output["note"].replace("follow-up minus baseline", "baseline minus follow-up").replace(
            "随访值减去基线值", "基线值减去随访值")
    output["method"] = " ".join([*notes, output["method"]])
    return output
