from flask import Blueprint, request, jsonify
from app import db
from app.models.case import CaseInfo, RiskResult
from app.services.model_service import predict_single, get_feature_importance, get_model
from app.utils.auth import login_required
from app.utils.log import add_log
from datetime import datetime

predict_bp = Blueprint('predict', __name__)

@predict_bp.route('/single', methods=['POST'])
@login_required
def predict_case():
    data = request.get_json()
    case_id = data.get('caseId', '')

    case = CaseInfo.query.filter_by(case_id=case_id).first()
    if not case:
        return jsonify({'code': 400, 'message': '案件不存在'})

    # 检查是否已预测
    existing = RiskResult.query.filter_by(case_id=case_id).first()
    if existing:
        return jsonify({'code': 200, 'message': '该案件已预测', 'data': existing.to_dict()})

    # 构建模型输入数据
    case_data = {
        'app_amt': case.app_amt,
        'sub_amt': case.sub_amt,
        'ben_spend': case.ben_spend,
        'cl_social_pay_amt': case.cl_social_pay_amt,
        'total_receipt_amt': case.total_receipt_amt,
        'pay_amt_usd': case.pay_amt_usd,
        'copay_pct': case.copay_pct,
        'org_pres_amt_value': case.org_pres_amt_value,
        'no_of_yr': case.no_of_yr,
        'cl_owner_pay_amt': case.cl_owner_pay_amt,
        'cl_self_cat_pay_amt': case.cl_self_cat_pay_amt,
        'ded_amt': case.ded_amt,
        'cl_line_no': case.cl_line_no,
        'fx_rate': case.fx_rate,
        'invoice_cnt': case.invoice_cnt,
        'prov_code': case.prov_code,
        'prov_level': case.prov_level,
        'mbr_type': case.mbr_type,
        'mbr_first_name': case.mbr_first_name,
        'insur_invoice_ind': case.insur_invoice_ind,
        'org_insur_invoice_ind': case.org_insur_invoice_ind,
        'payee_first_name': case.payee_first_name,
    }

    result = predict_single(case_data)
    if 'error' in result:
        return jsonify({'code': 400, 'message': result['error']})

    # 保存预测结果
    risk_result = RiskResult(
        case_id=case_id,
        risk_level=result['riskLevel'],
        probability=result['probability'],
        model_version=result['modelVersion'],
        predict_time=result['predictTime']
    )
    db.session.add(risk_result)

    # 正常和低风险自动通过，中高风险进入待复核
    if result['riskLevel'] <= 1:
        case.status = 'approved'
        risk_result.review_result = 'approved'
        risk_result.review_comment = '系统自动通过'
        risk_result.reviewer = 'system'
        risk_result.review_time = datetime.now()
        level_name = '正常' if result['riskLevel'] == 0 else '低风险'
        status_msg = f'{level_name}，自动通过'
    else:
        case.status = 'reviewing'
        status_msg = f'风险等级{result["riskLevel"]}，进入待复核'

    db.session.commit()

    add_log(request.user.get('username', ''), '风控预测', f'预测案件 {case_id}，{status_msg}', 'info')
    return jsonify({'code': 200, 'message': '预测完成', 'data': risk_result.to_dict()})

@predict_bp.route('/feature-importance', methods=['GET'])
@login_required
def feature_importance():
    importance = get_feature_importance()
    return jsonify({'code': 200, 'data': importance})

@predict_bp.route('/model-info', methods=['GET'])
@login_required
def model_info():
    model = get_model()
    if model is None:
        return jsonify({'code': 200, 'data': {'loaded': False, 'name': '未加载'}})

    # 获取当前活跃模型版本信息
    model_name = 'XGBoost风控模型'
    model_version = 'v1.0'
    try:
        from app.models.user import ModelVersion
        active_mv = ModelVersion.query.filter_by(status='active').first()
        if active_mv:
            model_name = active_mv.name
            model_version = active_mv.version
    except:
        pass

    return jsonify({
        'code': 200,
        'data': {
            'loaded': True,
            'name': model_name,
            'version': model_version,
            'nFeatures': model.n_features_in_,
            'nClasses': model.n_classes_
        }
    })

@predict_bp.route('/batch', methods=['POST'])
@login_required
def batch_predict():
    """批量预测所有未预测的案件"""
    cases = CaseInfo.query.filter(~CaseInfo.case_id.in_(
        db.session.query(RiskResult.case_id)
    )).all()

    results = []
    for case in cases:
        case_data = {
            'app_amt': case.app_amt,
            'sub_amt': case.sub_amt,
            'ben_spend': case.ben_spend,
            'cl_social_pay_amt': case.cl_social_pay_amt,
            'total_receipt_amt': case.total_receipt_amt,
            'pay_amt_usd': case.pay_amt_usd,
            'copay_pct': case.copay_pct,
            'org_pres_amt_value': case.org_pres_amt_value,
            'no_of_yr': case.no_of_yr,
            'cl_owner_pay_amt': case.cl_owner_pay_amt,
            'cl_self_cat_pay_amt': case.cl_self_cat_pay_amt,
            'ded_amt': case.ded_amt,
            'cl_line_no': case.cl_line_no,
            'fx_rate': case.fx_rate,
            'invoice_cnt': case.invoice_cnt,
            'prov_code': case.prov_code,
            'prov_level': case.prov_level,
            'mbr_type': case.mbr_type,
            'mbr_first_name': case.mbr_first_name,
            'insur_invoice_ind': case.insur_invoice_ind,
            'org_insur_invoice_ind': case.org_insur_invoice_ind,
            'payee_first_name': case.payee_first_name,
        }

        result = predict_single(case_data)
        if 'error' not in result:
            risk_result = RiskResult(
                case_id=case.case_id,
                risk_level=result['riskLevel'],
                probability=result['probability'],
                model_version=result['modelVersion'],
                predict_time=result['predictTime']
            )
            db.session.add(risk_result)
            # 正常和低风险自动通过，中高风险进入待复核
            if result['riskLevel'] <= 1:
                case.status = 'approved'
                risk_result.review_result = 'approved'
                risk_result.review_comment = '系统自动通过'
                risk_result.reviewer = 'system'
                risk_result.review_time = datetime.now()
                status_text = '已通过'
            else:
                case.status = 'reviewing'
                status_text = '待复核'
            results.append({
                'caseId': case.case_id,
                'riskLevel': result['riskLevel'],
                'riskLabel': ['正常', '低风险', '中风险', '高风险'][result['riskLevel']] or '未知',
                'probability': result['probability'],
                'status': status_text
            })

    db.session.commit()
    add_log(request.user.get('username', ''), '风控预测', f'批量预测 {len(results)} 条案件', 'info')
    return jsonify({'code': 200, 'message': f'批量预测完成，共处理 {len(results)} 条案件', 'data': {'results': results}})
