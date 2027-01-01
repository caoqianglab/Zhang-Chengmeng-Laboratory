"""Bilingual column headings for the evidence-synthesis grid."""
_EFFECT = ("Effect,SE", "效应,标准误")
_ARMS = ("n A,Mean A,SD A,n B,Mean B,SD B", "A 样本量,A 均值,A 标准差,B 样本量,B 均值,B 标准差")
_TRIAL = ("Events A,Total A,Events B,Total B", "A 事件数,A 总人数,B 事件数,B 总人数")
COLS = {
    "meta_ratio_se": ("Ratio,Lower,Upper", "比值,下限,上限"),
    "meta_combine_arms": ("n,Mean,SD", "样本量,均值,标准差"),
    "meta_change_sd": ("Pairs,Baseline SD,Follow-up SD,Correlation", "配对数,基线标准差,随访标准差,相关系数"),
    "meta_hedges": _ARMS,
    "meta_rom": _ARMS,
    "meta_peto": _TRIAL,
    "meta_mh_rr": _TRIAL,
    "meta_prevalence": ("Events,Total", "事件数,总人数"),
    "meta_fisher_z": ("Pearson r,n", "皮尔逊 r,样本量"),
    "meta_cumulative": _EFFECT,
    "meta_subgroups": ("Effect,SE,Subgroup", "效应,标准误,亚组编码"),
    "meta_q_profile": _EFFECT,
    "meta_tau_sensitivity": _EFFECT,
    "meta_egger": _EFFECT,
    "meta_begg": _EFFECT,
    "meta_pet_peese": _EFFECT,
    "meta_combine_p": ("p,Stouffer weight", "p 值,Stouffer 权重"),
    "meta_bucher": ("A vs C,SE of A vs C,B vs C,SE of B vs C", "A 对 C,相应标准误,B 对 C,相应标准误"),
    "meta_correlated": ("Effect,SE,Study ID", "效应,标准误,研究编码"),
    "meta_bayes": _EFFECT,
}
