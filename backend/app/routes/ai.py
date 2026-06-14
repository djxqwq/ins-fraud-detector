from flask import Blueprint, request, jsonify
from app.utils.auth import login_required
from app.models.case import CaseInfo, RiskResult
from app import db
from app.utils.ai_client import call_ai
from sqlalchemy import func

ai_bp = Blueprint('ai', __name__)

def generate_ai_report(case_data, risk_result):
    """生成 AI 风控报告"""
    risk_level = risk_result.get('riskLevel', 0) if risk_result else 0
    probability = risk_result.get('probability', 0) if risk_result else 0

    level_names = {0: '正常', 1: '低风险', 2: '中风险', 3: '高风险'}
    level_text = level_names.get(risk_level, '未知')

    prompt = f"""请根据以下医疗保险理赔案件数据，生成一份专业的 AI 风控分析报告：

【案件数据】
- 申请金额 (APP_AMT)：{case_data.get('app_amt', 0)}
- 赔付金额 (PAY_AMT_USD)：{case_data.get('pay_amt_usd', 0)}
- 共付比例 (COPAY_PCT)：{case_data.get('copay_pct', 0)}%
- 免赔额 (DED_AMT)：{case_data.get('ded_amt', 0)}
- 受益人花费 (BEN_SPEND)：{case_data.get('ben_spend', 0)}
- 社保支付 (CL_SOCIAL_PAY_AMT)：{case_data.get('cl_social_pay_amt', 0)}
- 业主支付 (CL_OWNER_PAY_AMT)：{case_data.get('cl_owner_pay_amt', 0)}
- 自费类别 (CL_SELF_CAT_PAY_AMT)：{case_data.get('cl_self_cat_pay_amt', 0)}
- 总收据金额 (TOTAL_RECEIPT_AMT)：{case_data.get('total_receipt_amt', 0)}
- 年龄 (NO_OF_YR)：{case_data.get('no_of_yr', 0)}
- 机构等级 (PROV_LEVEL)：{case_data.get('prov_level', '')}
- 会员类型 (MBR_TYPE)：{case_data.get('mbr_type', '')}

【模型预测结果】
- 风险等级：{level_text}
- 欺诈概率：{probability:.1%}

请生成包含以下内容的报告：
1. 风险等级判定说明
2. 关键特征分析（指出异常指标）
3. 风险建议（根据风险等级给出具体建议）
4. 结论

请用中文回答，格式清晰，专业严谨。"""

    messages = [
        {"role": "system", "content": "你是专业的医疗保险风控 AI 分析师，擅长分析理赔案件的风险特征。"},
        {"role": "user", "content": prompt}
    ]

    report = call_ai(messages)
    if not report:
        # 降级到模板报告
        if risk_level >= 2:
            suggestion = '建议立即启动人工复核流程，重点核查以下异常指标：'
        else:
            suggestion = '案件整体指标正常，建议通过审核：'

        report = f"""## AI 风控分析报告

### 一、风险等级判定
- **风险等级**：{level_text}
- **欺诈概率**：{probability:.1%}
- **模型**：XGBoost 风控模型 v1.0

### 二、关键特征分析
- 申请金额 (APP_AMT)：{case_data.get('app_amt', 0)}
- 赔付金额 (PAY_AMT_USD)：{case_data.get('pay_amt_usd', 0)}
- 共付比例 (COPAY_PCT)：{case_data.get('copay_pct', 0)}%
- 免赔额 (DED_AMT)：{case_data.get('ded_amt', 0)}

### 三、{suggestion}
1. 核实就诊机构资质与诊疗记录
2. 对比历史理赔数据是否存在异常模式
3. 确认发票金额与赔付金额的一致性

### 四、结论
该案件经 AI 模型分析，判定为**{level_text}**案件，欺诈概率为{probability:.1%}。
"""
    return report

@ai_bp.route('/report', methods=['POST'])
@login_required
def generate_report():
    data = request.get_json()
    case_id = data.get('caseId', '')

    case = CaseInfo.query.filter_by(case_id=case_id).first()
    if not case:
        return jsonify({'code': 400, 'message': '案件不存在'})

    risk_result = RiskResult.query.filter_by(case_id=case_id).first()
    case_data = {
        'app_amt': case.app_amt,
        'pay_amt_usd': case.pay_amt_usd,
        'copay_pct': case.copay_pct,
        'ded_amt': case.ded_amt,
        'ben_spend': case.ben_spend,
        'cl_social_pay_amt': case.cl_social_pay_amt,
        'cl_owner_pay_amt': case.cl_owner_pay_amt,
        'cl_self_cat_pay_amt': case.cl_self_cat_pay_amt,
        'total_receipt_amt': case.total_receipt_amt,
        'no_of_yr': case.no_of_yr,
        'prov_level': case.prov_level,
        'mbr_type': case.mbr_type,
    }

    report = generate_ai_report(case_data, risk_result.to_dict() if risk_result else None)

    # 保存报告
    if risk_result:
        risk_result.ai_report = report
        db.session.commit()

    return jsonify({'code': 200, 'data': {'report': report}})

@ai_bp.route('/chat', methods=['POST'])
@login_required
def ai_chat():
    data = request.get_json()
    question = data.get('question', '')

    # 获取系统统计数据
    total = CaseInfo.query.count()
    total_predicted = RiskResult.query.count()
    risk_count = RiskResult.query.filter(RiskResult.risk_level >= 2).count()
    high_count = RiskResult.query.filter_by(risk_level=3).count()
    medium_count = RiskResult.query.filter_by(risk_level=2).count()
    low_count = RiskResult.query.filter_by(risk_level=1).count()
    normal_count = RiskResult.query.filter_by(risk_level=0).count()
    reviewed = RiskResult.query.filter(RiskResult.review_result != '').count()
    approved = RiskResult.query.filter_by(review_result='approved').count()
    rejected = RiskResult.query.filter_by(review_result='rejected').count()
    fraud_rate = round(risk_count / total_predicted * 100, 1) if total_predicted > 0 else 0
    pass_rate = round(approved / reviewed * 100, 1) if reviewed > 0 else 0

    prompt = f"""你是医疗保险风控系统的 AI 助手。请回答用户的问题。

【系统当前数据】
- 总案件数：{total}
- 已预测：{total_predicted}
- 高风险：{high_count}，中风险：{medium_count}，低风险：{low_count}，正常：{normal_count}
- 已审核：{reviewed}（通过{approved}，拒赔{rejected}）
- 欺诈率：{fraud_rate}%
- 审核通过率：{pass_rate}%

用户问题：{question}

请用中文简洁回答，提供有用的分析和建议。"""

    messages = [
        {"role": "system", "content": "你是医疗保险风控系统的 AI 助手，帮助用户分析数据、解答问题。"},
        {"role": "user", "content": prompt}
    ]

    answer = call_ai(messages, temperature=0.7, max_tokens=1000)
    if not answer:
        answer = f'关于"{question}"的问题：当前系统共{total}条案件，欺诈率{fraud_rate}%。AI 服务暂时不可用，请稍后再试。'

    return jsonify({'code': 200, 'data': {'answer': answer}})

@ai_bp.route('/data-analysis', methods=['POST'])
@login_required
def data_analysis():
    total = CaseInfo.query.count()
    risk_count = RiskResult.query.filter(RiskResult.risk_level >= 2).count()
    total_predicted = RiskResult.query.count()
    high_count = RiskResult.query.filter_by(risk_level=3).count()
    medium_count = RiskResult.query.filter_by(risk_level=2).count()
    reviewed = RiskResult.query.filter(RiskResult.review_result != '').count()
    approved = RiskResult.query.filter_by(review_result='approved').count()
    fraud_rate = round(risk_count / total_predicted * 100, 1) if total_predicted > 0 else 0
    pass_rate = round(approved / reviewed * 100, 1) if reviewed > 0 else 0

    # 按医院统计
    prov_stats = db.session.query(CaseInfo.prov_name, func.count(CaseInfo.id))\
        .filter(CaseInfo.prov_name != '').group_by(CaseInfo.prov_name)\
        .order_by(func.count(CaseInfo.id).desc()).limit(3).all()
    top_prov = '、'.join([p[0] for p in prov_stats]) if prov_stats else '暂无数据'

    prompt = f"""你是医疗保险风控系统的数据分析师。请根据以下系统数据，生成一份简洁的分析报告。

【系统数据】
- 总案件数：{total}
- 已预测：{total_predicted}
- 高风险：{high_count}，中风险：{medium_count}
- 已审核：{reviewed}（通过{approved}）
- 欺诈率：{fraud_rate}%
- 审核通过率：{pass_rate}%
- 案件量最多的医院：{top_prov}

请生成包含以下内容的分析报告：
1. 整体情况概述
2. 风险分布分析
3. 关键发现
4. 建议措施

请用中文回答，简洁专业。"""

    messages = [
        {"role": "system", "content": "你是医疗保险风控系统的数据分析师，擅长从数据中发现风险趋势。"},
        {"role": "user", "content": prompt}
    ]

    analysis = call_ai(messages, temperature=0.7, max_tokens=1500)
    if not analysis:
        analysis = f'当前系统共处理理赔案件{total}件，其中高风险{high_count}件、中风险{medium_count}件，整体欺诈率为{fraud_rate}%。审核通过率{pass_rate}%。案件量最多的医院为{top_prov}。模型基于 23 维特征进行智能分析，其中 COPAY_PCT（共付比例）和 DED_AMT（免赔额）为最重要特征。系统运行正常，建议加强对中高风险案件的复核力度。'

    return jsonify({'code': 200, 'data': {'analysis': analysis}})

@ai_bp.route('/review-suggestion', methods=['POST'])
@login_required
def review_suggestion():
    data = request.get_json()
    case_id = data.get('caseId', '')
    case = CaseInfo.query.filter_by(case_id=case_id).first()
    if not case:
        return jsonify({'code': 400, 'message': '案件不存在'})

    risk_result = RiskResult.query.filter_by(case_id=case_id).first()
    if not risk_result:
        return jsonify({'code': 200, 'data': {'suggestion': '该案件尚未进行风控预测，请先执行预测。'}})

    level_names = {0: '正常', 1: '低风险', 2: '中风险', 3: '高风险'}
    level_text = level_names.get(risk_result.risk_level, '未知')

    prompt = f"""你是医疗保险理赔审核专家。请根据以下案件信息，给出审核建议。

【案件信息】
- 案件编号：{case.case_id}
- 诊断描述：{case.diag_desc or '未知'}
- 申请金额：{case.app_amt}
- 赔付金额：{case.pay_amt_usd}
- 共付比例：{case.copay_pct}%
- 免赔额：{case.ded_amt}
- 年龄：{case.no_of_yr}
- 机构等级：{case.prov_level or '未知'}

【模型预测结果】
- 风险等级：{level_text}
- 欺诈概率：{risk_result.probability:.1%}

请给出：
1. 风险点分析
2. 审核建议（通过/拒赔/进一步核查）
3. 具体核查建议

请用中文简洁回答。"""

    messages = [
        {"role": "system", "content": "你是专业的医疗保险理赔审核专家，擅长识别欺诈风险。"},
        {"role": "user", "content": prompt}
    ]

    suggestion = call_ai(messages, temperature=0.7, max_tokens=800)
    if not suggestion:
        # 降级到模板建议
        if risk_result.risk_level >= 2:
            suggestion = f'该案件风险等级为{level_text}，欺诈概率{risk_result.probability:.1%}。建议重点核查：1）就诊记录真实性；2）发票金额一致性；3）与历史理赔数据对比分析；4）投保人既往病史。建议驳回或转高级审核员处理。'
        else:
            suggestion = f'该案件风险等级为{level_text}，欺诈概率{risk_result.probability:.1%}。各项指标正常，建议通过审核。'

    return jsonify({'code': 200, 'data': {'suggestion': suggestion}})
