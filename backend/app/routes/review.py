from flask import Blueprint, request, jsonify
from app import db
from app.models.case import CaseInfo, RiskResult
from app.utils.auth import login_required
from app.utils.log import add_log
from datetime import datetime

review_bp = Blueprint('review', __name__)

@review_bp.route('/pending', methods=['GET'])
@login_required
def get_pending():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('pageSize', 10))
    source_file = request.args.get('sourceFile', '')

    # 中高风险案件（risk_level >= 2）且状态为 predicted 或 reviewing
    query = CaseInfo.query.join(RiskResult, CaseInfo.case_id == RiskResult.case_id)\
        .filter(RiskResult.risk_level >= 2)\
        .filter(CaseInfo.status.in_(['predicted', 'reviewing']))
    if source_file:
        query = query.filter(CaseInfo.source_file == source_file)
    total = query.count()
    cases = query.order_by(RiskResult.risk_level.desc(), RiskResult.probability.desc())\
        .offset((page-1)*page_size).limit(page_size).all()

    result_list = []
    for c in cases:
        d = c.to_dict()
        if c.risk_result:
            d['riskLevel'] = c.risk_result.risk_level
            d['probability'] = c.risk_result.probability
            d['aiReport'] = c.risk_result.ai_report or ''
        result_list.append(d)

    return jsonify({
        'code': 200,
        'data': {
            'list': result_list,
            'total': total
        }
    })

@review_bp.route('/submit', methods=['POST'])
@login_required
def submit_review():
    data = request.get_json()
    case_id = data.get('caseId', '')
    review_result = data.get('reviewResult', '') or data.get('conclusion', '')
    review_comment = data.get('reviewComment', '') or data.get('comment', '')

    case = CaseInfo.query.filter_by(case_id=case_id).first()
    if not case:
        return jsonify({'code': 400, 'message': '案件不存在'})

    risk_result = RiskResult.query.filter_by(case_id=case_id).first()
    if not risk_result:
        return jsonify({'code': 400, 'message': '该案件尚未进行风控预测'})

    risk_result.reviewer = request.user.get('username', '')
    risk_result.review_result = review_result
    risk_result.review_comment = review_comment
    risk_result.review_time = datetime.now()

    if review_result == 'approved':
        case.status = 'approved'
    elif review_result == 'rejected':
        case.status = 'rejected'
    else:
        case.status = 'reviewing'

    db.session.commit()
    add_log(request.user.get('username', ''), '审核审批', f'审核案件{case_id}，结果：{review_result}', 'info')
    return jsonify({'code': 200, 'message': '审核完成'})

@review_bp.route('/history', methods=['GET'])
@login_required
def review_history():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('pageSize', 10))

    query = RiskResult.query.filter(RiskResult.review_result != '')\
        .join(CaseInfo, CaseInfo.case_id == RiskResult.case_id)\
        .order_by(RiskResult.review_time.desc())
    total = query.count()
    results = query.offset((page-1)*page_size).limit(page_size).all()

    history_list = []
    for r in results:
        d = r.to_dict()
        # 关联案件基本信息
        case = CaseInfo.query.filter_by(case_id=r.case_id).first()
        if case:
            d['diagDesc'] = case.diag_desc
            d['appAmt'] = case.app_amt
            d['provName'] = case.prov_name
            d['status'] = case.status
        history_list.append(d)

    return jsonify({
        'code': 200,
        'data': {
            'list': history_list,
            'total': total
        }
    })
