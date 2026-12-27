"""Aggregate diagnostics for paired screening decisions and retrieval sets."""
from methods import fmt, result


def _counts(data, *keys):
    if not isinstance(data, dict):
        raise ValueError("Provide all count fields.")
    values = []
    for key in keys:
        value = data.get(key)
        if isinstance(value, str):
            value = value.strip()
            if value.isascii() and value.isdigit() and len(value) <= 16:
                value = int(value)
        elif isinstance(value, float) and value.is_integer():
            value = int(value)
        if type(value) is not int or not 0 <= value <= 10**12:
            name = key.replace("_", " ").capitalize()
            raise ValueError(f"{name} must be a whole number from 0 to 10¹².")
        values.append(value)
    if not sum(values):
        raise ValueError("Enter counts for at least one record.")
    return values


def _ratio(a, b):
    return a / b if b else None


def _format(value):
    if value is None:
        return "Undefined"
    return value if type(value) is int else fmt(value)


def _screening(data):
    no, a, b, yes = _counts(data, "neither", "a_only", "b_only", "both")
    discord = a + b
    n = no + yes + discord
    ia, ib = yes + a, yes + b
    total_yes = ia + ib
    total_no = 2*n - total_yes
    # Integer arithmetic for the chance terms avoids cancellation at sparse margins.
    k_chance = ia*ib + (n-ia)*(n-ib)  # denominator n²
    ac_chance = total_yes * total_no  # denominator 2n²
    kappa = _ratio((yes+no)*n - k_chance, n*n - k_chance)
    ac1 = _ratio(2*(yes+no)*n - ac_chance, 2*n*n - ac_chance)
    stats = {
        "records": n,
        "observed": (yes+no)/n,
        "positive": _ratio(2*yes, total_yes),
        "negative": _ratio(2*no, total_no),
        "kappa": kappa,
        "ac1": ac1,
        "disagreements": discord,
        "disagreement_rate": discord/n,
        "include_a": ia/n,
        "include_b": ib/n,
        "kappa_expected": k_chance/(n*n),
        "ac1_expected": ac_chance/(2*n*n),
    }
    display = [
        ("Records screened", "records", "Both reviewers decided"),
        ("Observed agreement", "observed", f"{yes+no} of {n} records"),
        ("Positive agreement", "positive", f"{2*yes} of {total_yes} include decisions"),
        ("Negative agreement", "negative", f"{2*no} of {total_no} exclude decisions"),
        ("Cohen’s κ", "kappa", "Separate reviewer margins"),
        ("Gwet’s AC1", "ac1", "Pooled binary margins"),
        ("Records to reconcile", "disagreements", f"{a} included by A alone, {b} by B alone"),
        ("Fraction to reconcile", "disagreement_rate", f"{discord} of {n} records"),
        ("Reviewer A inclusion", "include_a", f"{ia} of {n} records"),
        ("Reviewer B inclusion", "include_b", f"{ib} of {n} records"),
        ("Chance term for κ", "kappa_expected", "Product of margins for each decision, summed"),
        ("Chance term for AC1", "ac1_expected", "Twice the product of pooled decision proportions"),
    ]
    note = ("Use independent, pre-consensus decisions at one review stage. "
            "Agreement describes consistency between reviewers. Accuracy requires a reference decision. "
            "Resolve discordant records individually.")
    if any(x is None for x in stats.values()):
        note += " Undefined marks a zero denominator. A unanimous single category leaves κ undefined."
    return result("Screening agreement",
                  f"{n} paired binary decisions. Both reviewers included {yes} and excluded {no}. "
                  "Rates are proportions. Coefficients use different chance terms.",
                  ["Measure", "Value", "Basis"],
                  [[name, _format(stats[key]), basis] for name, key, basis in display],
                  note, metrics=stats)


def _overlap(data):
    a, b, shared = _counts(data, "unique_a", "unique_b", "shared")
    na, nb = a + shared, b + shared
    union = a + b + shared
    total = na + nb
    stats = {
        "union": union,
        "count_a": na,
        "count_b": nb,
        "shared": shared,
        "jaccard": shared/union,
        "unique_a": a,
        "unique_b": b,
        "contribution_a": a/union,
        "contribution_b": b/union,
        "growth_from_a": _ratio(b, na),
        "growth_from_b": _ratio(a, nb),
        "redundancy": shared/total,
    }
    display = [
        ("Observed union", "union", "Distinct records in either database"),
        ("Database A", "count_a", "A alone plus shared records"),
        ("Database B", "count_b", "B alone plus shared records"),
        ("Shared records", "shared", "One match per distinct record"),
        ("Jaccard similarity", "jaccard", f"{shared} shared / {union} distinct"),
        ("Records added by A", "unique_a", "A alone after searching B"),
        ("Records added by B", "unique_b", "B alone after searching A"),
        ("A contribution", "contribution_a", f"{a} A-only / {union} distinct"),
        ("B contribution", "contribution_b", f"{b} B-only / {union} distinct"),
        ("Growth from A to union", "growth_from_a", f"{b} added by B / {na} from A"),
        ("Growth from B to union", "growth_from_b", f"{a} added by A / {nb} from B"),
        ("Redundant fraction", "redundancy", f"{shared} excess copies / {total} retrieved"),
    ]
    note = ("Deduplicate each source first. Count the same unit in both lists, such as a report or a study. "
            "Growth is relative to the starting list and can exceed 1. "
            "These counts describe the retrieved records. Unseen publications and overall recall remain unknown.")
    if not na or not nb:
        note += " Growth from an empty list is undefined."
    return result("Two-database overlap",
                  f"{total} records across the two lists before cross-database matching. "
                  f"Removing {shared} duplicate copies leaves {union} distinct records. Rates are proportions.",
                  ["Measure", "Value", "Basis"],
                  [[name, _format(stats[key]), basis] for name, key, basis in display],
                  note, metrics=stats)


def handle(action, d):
    if action == "screening":
        return _screening(d)
    if action == "overlap":
        return _overlap(d)
    raise ValueError("Unknown literature diagnostic.")

