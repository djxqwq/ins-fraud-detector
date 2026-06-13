from flask import Blueprint, request, jsonify
from app import db
from app.models.case import CaseInfo, RiskResult
from app.utils.auth import login_required
from datetime import datetime

review_bp = Blueprint('review', __name__)

@review_bp.route('/pending', methods=['GET'])
@login_required
def get_pending():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('pageSize', 10))

    query = CaseInfo.query.filter(CaseInfo.status.in_(['predicted', 'reviewing']))
    total = query.count()
    cases = query.order_by(CaseInfo.create_time.desc()).offset((page-1)*page_size).limit(page_size).all()

    return jsonify({
        'code': 200,
        'data': {
            'list': [c.to_dict() for c in cases],
            'total': total
        }
    })

@review_bp.route('/submit', methods=['POST'])
@login_required
def submit_review():
    data = request.get_json()
    case_id = data.get('caseId', '')
    # 兼容前端两种字段名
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

    case.status = 'approved' if review_result == 'approved' else 'rejected'
    db.session.commit()

    return jsonify({'code': 200, 'message': '审核完成'})

@review_bp.route('/history', methods=['GET'])
@login_required
def review_history():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('pageSize', 10))

    query = RiskResult.query.filter(RiskResult.review_result != '').order_by(RiskResult.review_time.desc())
    total = query.count()
    results = query.offset((page-1)*page_size).limit(page_size).all()

    return jsonify({
        'code': 200,
        'data': {
            'list': [r.to_dict() for r in results],
            'total': total
        }
    })
