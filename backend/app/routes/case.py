from flask import Blueprint, request, jsonify
from app import db
from app.models.case import CaseInfo, RiskResult
from app.utils.auth import login_required
import pandas as pd
import io
import os

case_bp = Blueprint('case', __name__)

@case_bp.route('/create', methods=['POST'])
@login_required
def create_case():
    data = request.get_json()
    # 生成案件编号
    count = CaseInfo.query.count()
    case_id = f'CASE{str(count + 1).zfill(6)}'

    case = CaseInfo(
        case_id=case_id,
        cl_no=data.get('clNo', ''),
        diag_desc=data.get('diagDesc', ''),
        prov_name=data.get('provName', ''),
        app_amt=float(data.get('appAmt', 0) or 0),
        pay_amt_usd=float(data.get('payAmtUsd', 0) or 0),
        ben_spend=float(data.get('benSpend', 0) or 0),
        sub_amt=float(data.get('subAmt', 0) or 0),
        cl_social_pay_amt=float(data.get('clSocialPayAmt', 0) or 0),
        cl_owner_pay_amt=float(data.get('clOwnerPayAmt', 0) or 0),
        cl_self_cat_pay_amt=float(data.get('clSelfCatPayAmt', 0) or 0),
        total_receipt_amt=float(data.get('totalReceiptAmt', 0) or 0),
        copay_pct=float(data.get('copayPct', 0) or 0),
        ded_amt=float(data.get('dedAmt', 0) or 0),
        no_of_yr=float(data.get('noOfYr', 0) or 0),
        prov_level=data.get('provLevel', ''),
        mbr_type=data.get('mbrType', ''),
        mbr_first_name=data.get('mbrFirstName', ''),
        payee_first_name=data.get('payeeFirstName', ''),
        insur_invoice_ind=data.get('insurInvoiceInd', ''),
        org_insur_invoice_ind=data.get('orgInsurInvoiceInd', ''),
        invoice_cnt=float(data.get('invoiceCnt', 0) or 0),
        fx_rate=float(data.get('fxRate', 1) or 1),
        cl_line_no=float(data.get('clLineNo', 0) or 0),
        org_pres_amt_value=float(data.get('orgPresAmtValue', 0) or 0),
        status='pending',
        creator=request.user.get('username', 'system')
    )
    db.session.add(case)
    db.session.commit()
    return jsonify({'code': 200, 'message': '录入成功', 'data': {'caseId': case_id}})

@case_bp.route('/list', methods=['GET'])
@login_required
def get_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('pageSize', 10))
    keyword = request.args.get('keyword', '')
    risk_level = request.args.get('riskLevel', '')
    status = request.args.get('status', '')

    query = CaseInfo.query
    if keyword:
        query = query.filter(
            db.or_(CaseInfo.case_id.contains(keyword), CaseInfo.cl_no.contains(keyword))
        )
    if status:
        query = query.filter_by(status=status)

    # 风险等级筛选需要join
    if risk_level != '':
        case_ids = [r.case_id for r in RiskResult.query.filter_by(risk_level=int(risk_level)).all()]
        if case_ids:
            query = query.filter(CaseInfo.case_id.in_(case_ids))
        else:
            return jsonify({'code': 200, 'data': {'list': [], 'total': 0}})

    total = query.count()
    cases = query.order_by(CaseInfo.create_time.desc()).offset((page-1)*page_size).limit(page_size).all()

    return jsonify({
        'code': 200,
        'data': {
            'list': [c.to_dict() for c in cases],
            'total': total
        }
    })

@case_bp.route('/detail/<case_id>', methods=['GET'])
@login_required
def get_detail(case_id):
    case = CaseInfo.query.filter_by(case_id=case_id).first()
    if not case:
        return jsonify({'code': 400, 'message': '案件不存在'})
    result = case.to_dict()
    if case.risk_result:
        result['riskResult'] = case.risk_result.to_dict()
    return jsonify({'code': 200, 'data': result})

@case_bp.route('/import', methods=['POST'])
@login_required
def import_cases():
    file = request.files.get('file')
    if not file:
        return jsonify({'code': 400, 'message': '请上传文件'})

    try:
        df = pd.read_excel(file)
    except Exception as e:
        return jsonify({'code': 400, 'message': f'文件解析失败: {str(e)}'})

    count = CaseInfo.query.count()
    imported = 0

    for idx, row in df.iterrows():
        count += 1
        case_id = f'CASE{str(count).zfill(6)}'

        def safe_float(val):
            try:
                v = float(val)
                return v if not pd.isna(v) else 0.0
            except:
                return 0.0

        def safe_str(val):
            try:
                return str(val) if not pd.isna(val) else ''
            except:
                return ''

        case = CaseInfo(
            case_id=case_id,
            cl_no=safe_str(row.get('CL_NO', '')),
            line_no=safe_float(row.get('LINE_NO', 0)),
            diag_code=safe_str(row.get('DIAG_CODE', '')),
            diag_desc=safe_str(row.get('DIAG_DESC', '')),
            scma_oid_cl_line_status=safe_str(row.get('SCMA_OID_CL_LINE_STATUS', '')),
            org_pres_amt=safe_str(row.get('ORG_PRES_AMT', '')),
            org_pres_amt_value=safe_float(row.get('ORG_PRES_AMT_VALUE', 0)),
            app_amt=safe_float(row.get('APP_AMT', 0)),
            ben_spend=safe_float(row.get('BEN_SPEND', 0)),
            prov_code=safe_str(row.get('PROV_CODE', '')),
            prov_name=safe_str(row.get('PROV_NAME', '')),
            pay_amt=safe_str(row.get('PAY_AMT', '')),
            pay_amt_usd=safe_float(row.get('PAY_AMT_USD', 0)),
            mbr_no=safe_str(row.get('MBR_NO', '')),
            sub_amt=safe_float(row.get('SUB_AMT', 0)),
            cl_social_pay_amt=safe_float(row.get('CL_SOCIAL_PAY_AMT', 0)),
            cl_owner_pay_amt=safe_float(row.get('CL_OWNER_PAY_AMT', 0)),
            cl_self_cat_pay_amt=safe_float(row.get('CL_SELF_CAT_PAY_AMT', 0)),
            total_receipt_amt=safe_float(row.get('TOTAL_RECEIPT_AMT', 0)),
            copay_pct=safe_float(row.get('COPAY_PCT', 0)),
            ded_amt=safe_float(row.get('DED_AMT', 0)),
            no_of_yr=safe_float(row.get('NO_OF_YR', 0)),
            prov_level=safe_str(row.get('PROV_LEVEL', '')),
            mbr_type=safe_str(row.get('MBR_TYPE', '')),
            mbr_first_name=safe_str(row.get('MBR_FIRST_NAME', '')),
            payee_first_name=safe_str(row.get('PAYEE_FIRST_NAME', '')),
            insur_invoice_ind=safe_str(row.get('INSUR_INVOICE_IND', '')),
            org_insur_invoice_ind=safe_str(row.get('ORG_INSUR_INVOICE_IND', '')),
            invoice_cnt=safe_float(row.get('INVOICE_CNT', 0)),
            fx_rate=safe_float(row.get('FX_RATE', 1)),
            cl_line_no=safe_float(row.get('CL_LINE_NO', 0)),
            pocy_plan_desc=safe_str(row.get('POCY_PLAN_DESC', '')),
            status='pending',
            creator='import'
        )
        db.session.add(case)
        imported += 1

    db.session.commit()
    return jsonify({'code': 200, 'message': f'成功导入 {imported} 条案件'})

@case_bp.route('/export', methods=['GET'])
@login_required
def export_cases():
    cases = CaseInfo.query.all()
    data = []
    for c in cases:
        row = c.to_dict()
        data.append(row)
    df = pd.DataFrame(data)
    output = io.BytesIO()
    df.to_excel(output, index=False)
    output.seek(0)
    from flask import send_file
    return send_file(output, download_name='cases_export.xlsx', as_attachment=True)
