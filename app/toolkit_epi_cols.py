"""Column captions for the epidemiology data entry examples."""

COLS = {
    "epi_rate": ("Events,Person-years", "事件数,人年"),
    "epi_irr": ("Events A,Person-years A,Events B,Person-years B", "A 事件数,A 人年,B 事件数,B 人年"),
    "epi_dsr": ("Events,Person-years,Standard weight", "事件数,人年,标准权重"),
    "epi_smr": ("Observed,Person-years,Ref. rate per 1000 PY", "观察事件数,人年,参考率每千人年"),
    "epi_mh_rate": ("Events A,Person-years A,Events B,Person-years B", "A 事件数,A 人年,B 事件数,B 人年"),
    "epi_paf": ("Cases,Adjusted RR", "病例数,校正风险比"),
    "epi_pif": ("Current weight,Target weight,Relative risk", "当前权重,目标权重,相对风险"),
    "epi_interaction": ("Events,Total", "事件数,总人数"),
    "epi_evalue": ("Risk ratio,Lower bound,Upper bound", "风险比,下限,上限"),
    "epi_confounder": ("Observed RR,Factor in exposed,Factor in unexposed", "观察风险比,暴露组因素比例,未暴露组因素比例"),
    "epi_misclass": ("Events,Total,Sensitivity,Specificity", "事件数,总人数,灵敏度,特异度"),
    "epi_selection": ("Count,Inclusion probability", "频数,纳入概率"),
    "epi_strata": ("Events,Sample size,Population", "事件数,样本量,总体人数"),
    "epi_brr": ("Outcome,Full weight,Rep. 1,Rep. 2,Rep. 3,Rep. 4", "结局,全样本权重,重复权重 1,重复权重 2,重复权重 3,重复权重 4"),
    "epi_rake": ("Outcome,Weight,Code A,Code B,Target A,Target B", "结局,权重,类别 A,类别 B,目标占比 A,目标占比 B"),
    "epi_ipw": ("Exposure,Outcome,Propensity", "暴露,结局,倾向评分"),
    "epi_balance": ("Exposure,Weight,Covariate 1,Covariate 2", "暴露,权重,协变量 1,协变量 2"),
    "epi_concentration": ("Events,Population", "事件数,总体人数"),
    "epi_theil": ("Region code,Population,Mean resource", "大区编码,人口数,人均资源"),
    "epi_capture": ("Source A,Source B,Overlap", "来源 A 总数,来源 B 总数,重叠数"),
}
