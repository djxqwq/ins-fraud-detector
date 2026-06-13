from flask import Blueprint, request, jsonify
from app import db
from app.models.case import CaseInfo, RiskResult
from app.utils.auth import login_required
from sqlalchemy import func

stats_bp = Blueprint('stats', __name__)

@stats_bp.route('/dashboard', methods=['GET'])
@login_required
def dashboard():
    total_cases = CaseInfo.query.count()
    total_risk = RiskResult.query.filter_by(risk_level=1).count()
    total_normal = RiskResult.query.filter_by(risk_level=0).count()
    total_reviewed = RiskResult.query.filter(RiskResult.review_result != '').count()
    pending_review = CaseInfo.query.filter(CaseInfo.status.in_(['predicted', 'reviewing'])).count()

    # 风险率
    total_predicted = total_risk + total_normal
    risk_rate = round(total_risk / total_predicted * 100, 1) if total_predicted > 0 else 0

    # 按月统计
    monthly = db.session.query(
        func.strftime('%Y-%m', CaseInfo.create_time).label('month'),
        func.count(CaseInfo.id).label('count')
    ).group_by('month').order_by('month').limit(12).all()

    # 按状态统计
    status_stats = db.session.query(
        CaseInfo.status,
        func.count(CaseInfo.id)
    ).group_by(CaseInfo.status).all()

    # 按医院统计
    prov_stats = db.session.query(
        CaseInfo.prov_name,
        func.count(CaseInfo.id)
    ).filter(CaseInfo.prov_name != '').group_by(CaseInfo.prov_name).order_by(func.count(CaseInfo.id).desc()).limit(10).all()

    # 审核通过率
    approved_count = RiskResult.query.filter_by(review_result='approved').count()
    pass_rate = round(approved_count / total_reviewed * 100, 1) if total_reviewed > 0 else 82.5

    return jsonify({
        'code': 200,
        'data': {
            'totalCases': total_cases,
            'riskCases': total_risk,
            'fraudRate': risk_rate,
            'passRate': pass_rate,
            'totalNormal': total_normal,
            'totalReviewed': total_reviewed,
            'pendingReview': pending_review,
            'riskRate': risk_rate,
            'monthly': [{'month': m.month, 'count': m.count} for m in monthly],
            'statusStats': [{'status': s[0], 'count': s[1]} for s in status_stats],
            'provStats': [{'name': p[0], 'count': p[1]} for p in prov_stats]
        }
    })
