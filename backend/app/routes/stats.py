from flask import Blueprint, request, jsonify
from app import db
from app.models.case import CaseInfo, RiskResult
from app.utils.auth import login_required
from app.utils.log import add_log
from sqlalchemy import func
from datetime import datetime, timedelta

stats_bp = Blueprint('stats', __name__)

@stats_bp.route('/dashboard', methods=['GET'])
@login_required
def dashboard():
    total_cases = CaseInfo.query.count()
    total_risk = RiskResult.query.filter(RiskResult.risk_level >= 2).count()
    total_normal = RiskResult.query.filter(RiskResult.risk_level == 0).count()
    total_low = RiskResult.query.filter(RiskResult.risk_level == 1).count()
    total_medium = RiskResult.query.filter(RiskResult.risk_level == 2).count()
    total_high = RiskResult.query.filter(RiskResult.risk_level == 3).count()
    total_reviewed = RiskResult.query.filter(RiskResult.review_result != '').count()
    pending_review = CaseInfo.query.filter(CaseInfo.status.in_(['predicted', 'reviewing'])).count()

    # 风险率
    total_predicted = RiskResult.query.count()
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
    pass_rate = round(approved_count / total_reviewed * 100, 1) if total_reviewed > 0 else 0

    # 异常波动预警：检查最近7天欺诈率是否异常
    alert = None
    seven_days_ago = datetime.now() - timedelta(days=7)
    recent_cases = CaseInfo.query.filter(CaseInfo.create_time >= seven_days_ago).count()
    if recent_cases > 0:
        recent_risk = RiskResult.query.join(CaseInfo, RiskResult.case_id == CaseInfo.case_id)\
            .filter(CaseInfo.create_time >= seven_days_ago, RiskResult.risk_level >= 2).count()
        recent_rate = round(recent_risk / recent_cases * 100, 1)
        if recent_rate > 30:
            alert = {
                'type': 'fraud_rate',
                'message': f'近7天欺诈率异常偏高({recent_rate}%)，超过预警阈值(30%)',
                'level': 'warning'
            }

    return jsonify({
        'code': 200,
        'data': {
            'totalCases': total_cases,
            'riskCases': total_risk,
            'fraudRate': risk_rate,
            'passRate': pass_rate,
            'totalNormal': total_normal,
            'totalLow': total_low,
            'totalMedium': total_medium,
            'totalHigh': total_high,
            'totalReviewed': total_reviewed,
            'pendingReview': pending_review,
            'riskRate': risk_rate,
            'monthly': [{'month': m.month, 'count': m.count} for m in monthly],
            'statusStats': [{'status': s[0], 'count': s[1]} for s in status_stats],
            'provStats': [{'name': p[0], 'count': p[1]} for p in prov_stats],
            'alert': alert
        }
    })

@stats_bp.route('/chart', methods=['GET'])
@login_required
def chart_data():
    """图表数据接口"""
    chart_type = request.args.get('type', 'trend')
    source_file = request.args.get('sourceFile', '')

    if chart_type == 'trend':
        # 案件量与欺诈率趋势（按月）
        monthly = db.session.query(
            func.strftime('%Y-%m', CaseInfo.create_time).label('month'),
            func.count(CaseInfo.id).label('total'),
        ).group_by('month').order_by('month').limit(12).all()

        result = []
        for m in monthly:
            month_cases = CaseInfo.query.filter(
                func.strftime('%Y-%m', CaseInfo.create_time) == m.month
            )
            if source_file:
                month_cases = month_cases.filter(CaseInfo.source_file == source_file)
            month_cases = month_cases.all()
            case_ids = [c.case_id for c in month_cases]
            risk_count = RiskResult.query.filter(
                RiskResult.case_id.in_(case_ids), RiskResult.risk_level >= 2
            ).count() if case_ids else 0
            fraud_rate = round(risk_count / m.total * 100, 1) if m.total > 0 else 0
            result.append({
                'month': m.month,
                'caseCount': m.total,
                'fraudRate': fraud_rate
            })
        return jsonify({'code': 200, 'data': result})

    elif chart_type == 'age':
        # 年龄段风险分布
        age_groups = {
            '0-18': (0, 18), '19-30': (19, 30), '31-45': (31, 45),
            '46-60': (46, 60), '61+': (61, 999)
        }
        result = []
        for name, (low, high) in age_groups.items():
            cases = CaseInfo.query.filter(CaseInfo.no_of_yr >= low, CaseInfo.no_of_yr <= high)
            if source_file:
                cases = cases.filter(CaseInfo.source_file == source_file)
            cases = cases.all()
            case_ids = [c.case_id for c in cases]
            risk_count = RiskResult.query.filter(
                RiskResult.case_id.in_(case_ids), RiskResult.risk_level >= 2
            ).count() if case_ids else 0
            result.append({
                'name': name,
                'total': len(cases),
                'riskCount': risk_count
            })
        return jsonify({'code': 200, 'data': result})

    elif chart_type == 'hospital':
        # 医院案件量
        prov_stats = db.session.query(
            CaseInfo.prov_name,
            func.count(CaseInfo.id).label('total')
        ).filter(CaseInfo.prov_name != '').group_by(CaseInfo.prov_name)\
         .order_by(func.count(CaseInfo.id).desc()).limit(10).all()
        result = []
        for p in prov_stats:
            cases = CaseInfo.query.filter_by(prov_name=p[0])
            if source_file:
                cases = cases.filter(CaseInfo.source_file == source_file)
            cases = cases.all()
            case_ids = [c.case_id for c in cases]
            risk_count = RiskResult.query.filter(
                RiskResult.case_id.in_(case_ids), RiskResult.risk_level >= 2
            ).count() if case_ids else 0
            result.append({
                'name': p[0],
                'total': p[1],
                'riskCount': risk_count
            })
        return jsonify({'code': 200, 'data': result})

    elif chart_type == 'status':
        # 处理状态统计
        status_stats = db.session.query(
            CaseInfo.status,
            func.count(CaseInfo.id)
        )
        if source_file:
            status_stats = status_stats.filter(CaseInfo.source_file == source_file)
        status_stats = status_stats.group_by(CaseInfo.status).all()
        status_names = {'pending': '待预测', 'predicted': '已预测', 'reviewing': '复核中',
                       'approved': '已通过', 'rejected': '已拒赔', 'archived': '已归档'}
        result = [{'name': status_names.get(s[0], s[0]), 'value': s[1]} for s in status_stats]
        return jsonify({'code': 200, 'data': result})

    return jsonify({'code': 400, 'message': '未知图表类型'})

@stats_bp.route('/alert', methods=['GET'])
@login_required
def get_alert():
    """获取异常预警信息"""
    alert = None
    seven_days_ago = datetime.now() - timedelta(days=7)
    recent_cases = CaseInfo.query.filter(CaseInfo.create_time >= seven_days_ago).count()

    if recent_cases > 0:
        recent_risk = RiskResult.query.join(CaseInfo, RiskResult.case_id == CaseInfo.case_id)\
            .filter(CaseInfo.create_time >= seven_days_ago, RiskResult.risk_level >= 2).count()
        recent_rate = round(recent_risk / recent_cases * 100, 1)

        if recent_rate > 30:
            alert = {
                'type': 'fraud_rate',
                'message': f'近7天欺诈率异常偏高({recent_rate}%)，超过预警阈值(30%)',
                'level': 'warning',
                'count': recent_risk,
                'rate': recent_rate
            }

    # 检查高风险案件数量
    high_risk_count = RiskResult.query.filter_by(risk_level=3).count()
    if high_risk_count > 10:
        if not alert:
            alert = {
                'type': 'high_risk',
                'message': f'当前系统存在{high_risk_count}件高风险案件，建议优先处理',
                'level': 'error',
                'count': high_risk_count
            }

    return jsonify({
        'code': 200,
        'data': alert
    })
