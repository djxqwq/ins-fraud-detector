from flask import Blueprint, request, jsonify
from app.utils.auth import login_required
from app.models.case import CaseInfo, RiskResult
import random

ai_bp = Blueprint('ai', __name__)

def generate_ai_report(case_data, risk_result):
    """生成AI风控报告"""
    risk_level = risk_result.get('riskLevel', 0) if risk_result else 0
    probability = risk_result.get('probability', 0) if risk_result else 0

    if risk_level == 1:
        level_text = '高风险'
        suggestion = '建议立即启动人工复核流程，重点核查以下异常指标：'
    else:
        level_text = '低风险'
        suggestion = '案件整体指标正常，建议通过审核：'

    report = f"""## AI风控分析报告

### 一、风险等级判定
- **风险等级**：{level_text}
- **欺诈概率**：{probability:.1%}
- **模型**：XGBoost风控模型 v1.0

### 二、关键特征分析
- 申请金额(APP_AMT)：{case_data.get('app_amt', 0)}
- 赔付金额(PAY_AMT_USD)：{case_data.get('pay_amt_usd', 0)}
- 共付比例(COPAY_PCT)：{case_data.get('copay_pct', 0)}%
- 免赔额(DED_AMT)：{case_data.get('ded_amt', 0)}

### 三、{suggestion}
1. 核实就诊机构资质与诊疗记录
2. 对比历史理赔数据是否存在异常模式
3. 确认发票金额与赔付金额的一致性

### 四、结论
该案件经AI模型分析，判定为**{level_text}**案件，欺诈概率为{probability:.1%}。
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
    }

    report = generate_ai_report(case_data, risk_result.to_dict() if risk_result else None)

    # 保存报告
    if risk_result:
        risk_result.ai_report = report
        from app import db
        db.session.commit()

    return jsonify({'code': 200, 'data': {'report': report}})

@ai_bp.route('/chat', methods=['POST'])
@login_required
def ai_chat():
    data = request.get_json()
    question = data.get('question', '')

    # 模拟AI回答
    if '风险' in question or '欺诈' in question:
        answer = '根据当前系统数据分析，整体欺诈率约为15-20%。高风险案件主要集中在大额理赔和频繁就诊的情况。建议关注COPAY_PCT和DED_AMT等关键特征指标。'
    elif '模型' in question:
        answer = '当前使用的风控模型为XGBoost分类器，包含23个特征维度，其中最重要的特征为ORG_PRES_AMT_VALUE（原始金额）、COPAY_PCT（共付比例）和DED_AMT（免赔额）。模型采用二分类输出，0表示正常，1表示欺诈。'
    elif '统计' in question or '数据' in question:
        from app.models.case import CaseInfo
        total = CaseInfo.query.count()
        answer = f'当前系统共录入{total}条理赔案件数据。数据来源于医疗保险理赔记录，包含就诊信息、金额信息、机构信息等多个维度。'
    else:
        answer = f'关于"{question}"的问题：本系统基于XGBoost模型对医疗保险理赔案件进行智能风控分析，支持四级风险分级、人工复核审批、数据可视化等功能。您可以询问关于风险指标、模型信息、数据统计等方面的问题。'

    return jsonify({'code': 200, 'data': {'answer': answer}})

@ai_bp.route('/data-analysis', methods=['POST'])
@login_required
def data_analysis():
    from app import db
    from sqlalchemy import func
    total = CaseInfo.query.count()
    risk_count = RiskResult.query.filter_by(risk_level=1).count()
    total_predicted = RiskResult.query.count()
    risk_rate = round(risk_count / total_predicted * 100, 1) if total_predicted > 0 else 0

    analysis = f'当前系统共处理理赔案件{total}件，其中风险案件{risk_count}件，整体欺诈率为{risk_rate}%。模型基于23维特征进行智能分析，其中COPAY_PCT（共付比例）和DED_AMT（免赔额）为最重要特征。系统运行正常，建议加强对中高风险案件的复核力度。'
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
    if risk_result and risk_result.risk_level == 1:
        suggestion = '该案件欺诈概率较高，建议重点核查就诊记录真实性、发票金额一致性，并与历史理赔数据对比分析。建议驳回或转高级审核员处理。'
    else:
        suggestion = '该案件各项指标正常，欺诈概率较低，建议通过审核。'

    return jsonify({'code': 200, 'data': {'suggestion': suggestion}})
