from flask import Blueprint, request, jsonify, send_from_directory
from app import db
from app.models.case import CaseInfo, RiskResult
from app.utils.auth import login_required
from app.utils.log import add_log
from datetime import datetime
import os

review_bp = Blueprint('review', __name__)

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'uploads')
os.makedirs(UPLOAD_DIR, exist_ok=True)

@review_bp.route('/add', methods=['POST'])
@login_required
def add_to_review():
    """将案件添加到复核队列"""
    data = request.get_json()
    case_id = data.get('caseId', '')

    case = CaseInfo.query.filter_by(case_id=case_id).first()
    if not case:
        return jsonify({'code': 400, 'message': '案件不存在'})

    risk_result = RiskResult.query.filter_by(case_id=case_id).first()
    if not risk_result:
        return jsonify({'code': 400, 'message': '该案件尚未进行风控预测'})

    case.status = 'reviewing'
    db.session.commit()
    add_log(request.user.get('username', ''), '审核审批', f'将案件{case_id}添加到复核队列', 'info')
    return jsonify({'code': 200, 'message': '已添加到复核队列'})

@review_bp.route('/pending', methods=['GET'])
@login_required
def get_pending():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('pageSize', 1000))
    source_file = request.args.get('sourceFile', '')

    # 待复核案件（状态为 reviewing）
    query = CaseInfo.query.join(RiskResult, CaseInfo.case_id == RiskResult.case_id)\
        .filter(CaseInfo.status == 'reviewing')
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
        case.status = 'reviewed'
    elif review_result == 'rejected':
        case.status = 'rejected'
    else:
        case.status = 'reviewing'

    db.session.commit()
    add_log(request.user.get('username', ''), '审核审批', f'审核案件{case_id}，结果：{review_result}', 'info')
    return jsonify({'code': 200, 'message': '审核完成'})

@review_bp.route('/upload', methods=['POST'])
@login_required
def upload_file():
    """上传佐证材料"""
    file = request.files.get('file')
    if not file:
        return jsonify({'code': 400, 'message': '请选择文件'})

    # 保存文件
    filename = file.filename
    filepath = os.path.join(UPLOAD_DIR, filename)
    file.save(filepath)

    add_log(request.user.get('username', ''), '审核审批', f'上传佐证材料 {filename}', 'info')
    return jsonify({'code': 200, 'message': '上传成功', 'data': {'filename': filename, 'path': filepath}})

@review_bp.route('/history', methods=['GET'])
@login_required
def review_history():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('pageSize', 10))

    # 只查询人工复核过的案件（排除系统自动通过的）
    query = RiskResult.query.filter(RiskResult.review_result != '')\
        .filter(RiskResult.reviewer != 'system')\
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
