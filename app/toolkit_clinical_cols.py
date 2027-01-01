"""Data entry headers ordered to match the clinical calculator examples."""

_SURV = ('Time,Event', '时间,事件')
_GROUP = ('Time,Event,Group', '时间,事件,组别')
_PRED = ('Outcome,Probability', '结局,预测概率')
_ARMS = ('Events A,Total A,Events B,Total B', 'A 事件数,A 总人数,B 事件数,B 总人数')

COLS = {
    'clin_km': _SURV,
    'clin_followup': _SURV,
    'clin_logrank': _GROUP,
    'clin_rmst': _GROUP,
    'clin_competing': ('Time,Event type', '时间,事件类型'),
    'clin_cox': _GROUP,
    'clin_accuracy': ('TP,FP,FN,TN', '真阳性,假阳性,假阴性,真阴性'),
    'clin_transport': ('Prevalence', '患病率'),
    'clin_diag_size': ('Sensitivity,Specificity,Prevalence', '灵敏度,特异度,患病率'),
    'clin_delong': ('Outcome,Score A,Score B', '结局,评分 A,评分 B'),
    'clin_calibration': _PRED,
    'clin_reliability': _PRED,
    'clin_scores': _PRED,
    'clin_netbenefit': _PRED,
    'clin_pr': ('Outcome,Score', '结局,评分'),
    'clin_schoenfeld': ('Hazard ratio,Event fraction', '风险比,事件比例'),
    'clin_binary_size': ('Risk A,Risk B', 'A 事件概率,B 事件概率'),
    'clin_noninferiority': _ARMS,
    'clin_tipping': ('Events A,Observed A,Randomized A,Events B,Observed B,Randomized B',
                     'A 事件数,A 观察人数,A 随机人数,B 事件数,B 观察人数,B 随机人数'),
    'clin_fragility': _ARMS,
}
