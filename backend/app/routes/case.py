from flask import Blueprint, request, jsonify
from app import db
from app.models.case import CaseInfo, RiskResult
from app.utils.auth import login_required
from app.utils.log import add_log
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

    # 数据校验 - AI录入异常提醒
    warnings = []
    app_amt = float(data.get('appAmt', 0) or 0)
    no_of_yr = float(data.get('noOfYr', 0) or 0)
    copay_pct = float(data.get('copayPct', 0) or 0)
    ded_amt = float(data.get('dedAmt', 0) or 0)
    pay_amt_usd = float(data.get('payAmtUsd', 0) or 0)

    if no_of_yr > 100 or no_of_yr < 0:
        warnings.append(f'年龄{no_of_yr}岁异常，请确认')
    if app_amt < 0:
        warnings.append(f'申请金额为负数，请确认')
    if app_amt > 1000000:
        warnings.append(f'申请金额{app_amt}元异常偏高，请确认')
    if copay_pct > 100 or copay_pct < 0:
        warnings.append(f'共付比例{copay_pct}%异常，请确认')
    if ded_amt < 0:
        warnings.append(f'免赔额为负数，请确认')
    if pay_amt_usd > app_amt and app_amt > 0:
        warnings.append(f'赔付金额({pay_amt_usd})大于申请金额({app_amt})，逻辑矛盾')

    case = CaseInfo(
        case_id=case_id,
        cl_no=data.get('clNo', ''),
        diag_desc=data.get('diagDesc', ''),
        prov_name=data.get('provName', ''),
        app_amt=app_amt,
        pay_amt_usd=pay_amt_usd,
        ben_spend=float(data.get('benSpend', 0) or 0),
        sub_amt=float(data.get('subAmt', 0) or 0),
        cl_social_pay_amt=float(data.get('clSocialPayAmt', 0) or 0),
        cl_owner_pay_amt=float(data.get('clOwnerPayAmt', 0) or 0),
        cl_self_cat_pay_amt=float(data.get('clSelfCatPayAmt', 0) or 0),
        total_receipt_amt=float(data.get('totalReceiptAmt', 0) or 0),
        copay_pct=copay_pct,
        ded_amt=ded_amt,
        no_of_yr=no_of_yr,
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
        creator=request.user.get('username', 'system'),
        source_file='手动录入'
    )
    db.session.add(case)
    db.session.commit()
    add_log(request.user.get('username', ''), '案件管理', f'录入案件 {case_id}', 'info')
    return jsonify({
        'code': 200,
        'message': '录入成功',
        'data': {'caseId': case_id, 'warnings': warnings}
    })

@case_bp.route('/list', methods=['GET'])
@login_required
def get_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('pageSize', 10))
    keyword = request.args.get('keyword', '')
    risk_level = request.args.get('riskLevel', '')
    status = request.args.get('status', '')
    source_file = request.args.get('sourceFile', '')

    query = CaseInfo.query
    if keyword:
        query = query.filter(
            db.or_(CaseInfo.case_id.contains(keyword), CaseInfo.cl_no.contains(keyword))
        )
    if status:
        query = query.filter_by(status=status)
    if source_file:
        query = query.filter_by(source_file=source_file)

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

@case_bp.route('/sources', methods=['GET'])
@login_required
def get_sources():
    sources = db.session.query(CaseInfo.source_file)\
        .filter(CaseInfo.source_file != '')\
        .distinct().order_by(CaseInfo.source_file).all()
    return jsonify({'code': 200, 'data': [s[0] for s in sources]})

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

@case_bp.route('/delete/<case_id>', methods=['DELETE'])
@login_required
def delete_case(case_id):
    case = CaseInfo.query.filter_by(case_id=case_id).first()
    if not case:
        return jsonify({'code': 400, 'message': '案件不存在'})
    # 同时删除关联的预测结果
    RiskResult.query.filter_by(case_id=case_id).delete()
    db.session.delete(case)
    db.session.commit()
    add_log(request.user.get('username', ''), '案件管理', f'删除案件 {case_id}', 'warning')
    return jsonify({'code': 200, 'message': '删除成功'})

@case_bp.route('/import', methods=['POST'])
@login_required
def import_cases():
    file = request.files.get('file')
    if not file:
        return jsonify({'code': 400, 'message': '请上传文件'})

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ('.xlsx', '.xls', '.csv'):
        return jsonify({'code': 400, 'message': '仅支持 xlsx/xls/csv 格式'})

    try:
        if ext == '.csv':
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)
    except Exception as e:
        return jsonify({'code': 400, 'message': f'文件解析失败: {str(e)}'})

    if df.empty:
        return jsonify({'code': 400, 'message': '文件为空'})

    # ========== 自动识别列名映射 ==========
    # Excel列名(小写去空格) -> 数据库字段名
    _col_map = {
        'appid': 'case_id', 'caseid': 'case_id', '案件编号': 'case_id',
        'clno': 'cl_no', '理赔编号': 'cl_no',
        'lineno': 'line_no', '行号': 'line_no',
        'incurdatefrom': 'incur_date_from', '发生日期起': 'incur_date_from',
        'incurdateto': 'incur_date_to', '发生日期止': 'incur_date_to',
        'benhead': 'ben_head', '受益人': 'ben_head',
        'diagcode': 'diag_code', '诊断代码': 'diag_code',
        'diagdesc': 'diag_desc', '诊断描述': 'diag_desc',
        'scmaoidcllinestatus': 'scma_oid_cl_line_status', '状态': 'scma_oid_cl_line_status',
        'orgpresamt': 'org_pres_amt',
        'orgpresamtvalue': 'org_pres_amt_value',
        'appamt': 'app_amt', '申请金额': 'app_amt',
        'benspend': 'ben_spend', '受益人花费': 'ben_spend',
        'provcode': 'prov_code', '机构代码': 'prov_code',
        'provname': 'prov_name', '机构名称': 'prov_name',
        'paydate': 'pay_date', '支付日期': 'pay_date',
        'payamt': 'pay_amt', '支付金额': 'pay_amt',
        'payamtusd': 'pay_amt_usd',
        'mbrno': 'mbr_no', '会员编号': 'mbr_no',
        'subamt': 'sub_amt',
        'clsocialpayamt': 'cl_social_pay_amt',
        'clownerpayamt': 'cl_owner_pay_amt',
        'clselfcatpayamt': 'cl_self_cat_pay_amt',
        'totalreceiptamt': 'total_receipt_amt',
        'copaypct': 'copay_pct',
        'dedamt': 'ded_amt',
        'noofyr': 'no_of_yr', '年龄': 'no_of_yr',
        'provlevel': 'prov_level', '机构等级': 'prov_level',
        'mbrtype': 'mbr_type', '会员类型': 'mbr_type',
        'mbrfirstname': 'mbr_first_name',
        'payeefirstname': 'payee_first_name',
        'insurinvoiceind': 'insur_invoice_ind',
        'orginsurinvoiceind': 'org_insur_invoice_ind',
        'invoicecnt': 'invoice_cnt', '发票数量': 'invoice_cnt',
        'fxrate': 'fx_rate', '汇率': 'fx_rate',
        'cllineno': 'cl_line_no',
        'pocyplandesc': 'pocy_plan_desc', '计划描述': 'pocy_plan_desc',
    }

    _numeric_fields = {
        'line_no', 'org_pres_amt_value', 'app_amt', 'ben_spend', 'pay_amt_usd',
        'sub_amt', 'cl_social_pay_amt', 'cl_owner_pay_amt', 'cl_self_cat_pay_amt',
        'total_receipt_amt', 'copay_pct', 'ded_amt', 'no_of_yr', 'invoice_cnt',
        'fx_rate', 'cl_line_no',
    }

    def _safe_float(val):
        if val is None or val == '' or (isinstance(val, float) and pd.isna(val)):
            return 0.0
        try:
            return float(val)
        except (ValueError, TypeError):
            return 0.0

    def _safe_str(val):
        if val is None or (isinstance(val, float) and pd.isna(val)):
            return ''
        return str(val)

    # 构建 实际Excel列 -> 数据库字段 的映射
    excel_to_db = {}
    used_db = set()
    for col in df.columns:
        col_key = str(col).strip().lower().replace(' ', '').replace('_', '').replace('-', '')
        if col_key in _col_map:
            db_field = _col_map[col_key]
            if db_field not in used_db:
                excel_to_db[col] = db_field
                used_db.add(db_field)

    if not excel_to_db:
        return jsonify({
            'code': 400,
            'message': f'无法识别任何列。Excel列名: {", ".join(str(c) for c in df.columns[:10])}'
        })

    # ========== 删除同来源的旧数据 ==========
    source_file = file.filename
    old_count = CaseInfo.query.filter_by(source_file=source_file).count()
    if old_count > 0:
        CaseInfo.query.filter_by(source_file=source_file).delete()
        db.session.commit()

    # ========== 获取当前最大 case_id 编号 ==========
    from sqlalchemy import func
    max_case = db.session.query(func.max(CaseInfo.id)).scalar() or 0

    # ========== 逐行导入 ==========
    imported = 0
    skipped = 0
    warnings = []

    for idx, row in df.iterrows():
        max_case += 1
        case_id = f'CASE{str(max_case).zfill(6)}'

        case_data = {}
        for excel_col, db_field in excel_to_db.items():
            val = row[excel_col]
            if db_field in _numeric_fields:
                case_data[db_field] = _safe_float(val)
            else:
                case_data[db_field] = _safe_str(val)

        # 数据校验
        app_amt = case_data.get('app_amt', 0)
        no_of_yr = case_data.get('no_of_yr', 0)
        copay_pct = case_data.get('copay_pct', 0)
        pay_amt_usd = case_data.get('pay_amt_usd', 0)

        if no_of_yr > 100:
            warnings.append(f'行{idx+2}: 年龄{no_of_yr}异常')
        if app_amt > 1000000:
            warnings.append(f'行{idx+2}: 金额{app_amt}异常偏高')
        if pay_amt_usd > app_amt and app_amt > 0:
            warnings.append(f'行{idx+2}: 赔付金额大于申请金额')

        case_data['case_id'] = case_id
        case_data['status'] = 'pending'
        case_data['creator'] = request.user.get('username', 'import')
        case_data['source_file'] = file.filename

        try:
            case = CaseInfo(**case_data)
            db.session.add(case)
            imported += 1
        except Exception as e:
            skipped += 1
            if len(warnings) < 10:
                warnings.append(f'行{idx+2}: {str(e)}')

    db.session.commit()
    log_msg = f'批量导入 {imported} 条案件'
    if old_count > 0:
        log_msg += f'（替换旧数据{old_count}条）'
    if skipped > 0:
        log_msg += f'（跳过{skipped}条）'
    add_log(request.user.get('username', ''), '案件管理', log_msg, 'info')
    return jsonify({
        'code': 200,
        'message': f'成功导入 {imported} 条案件' + (f'，跳过 {skipped} 条' if skipped else ''),
        'data': {
            'imported': imported,
            'skipped': skipped,
            'total': len(df),
            'sourceFile': file.filename,
            'mappedColumns': {str(k): v for k, v in excel_to_db.items()},
            'warnings': warnings,
        }
    })

@case_bp.route('/export', methods=['GET'])
@login_required
def export_cases():
    case_ids = request.args.get('ids', '')
    if case_ids:
        ids = case_ids.split(',')
        cases = CaseInfo.query.filter(CaseInfo.case_id.in_(ids)).all()
    else:
        cases = CaseInfo.query.all()

    data = []
    for c in cases:
        row = c.to_dict()
        # 添加风险等级中文名
        risk_level_names = {0: '正常', 1: '低风险', 2: '中风险', 3: '高风险'}
        row['riskLevelName'] = risk_level_names.get(row.get('riskLevel'), '未知')
        status_names = {'pending': '待预测', 'reviewing': '待复核', 'reviewed': '已复核',
                       'approved': '已通过', 'rejected': '已拒赔', 'archived': '已归档'}
        row['statusName'] = status_names.get(row.get('status'), row.get('status', ''))
        data.append(row)
    df = pd.DataFrame(data)
    output = io.BytesIO()
    df.to_excel(output, index=False)
    output.seek(0)
    from flask import send_file
    add_log(request.user.get('username', ''), '案件管理', f'导出 {len(cases)} 条案件', 'info')
    return send_file(output, download_name='cases_export.xlsx', as_attachment=True)

@case_bp.route('/status/<case_id>', methods=['PUT'])
@login_required
def update_status(case_id):
    """更新案件状态"""
    data = request.get_json()
    new_status = data.get('status', '')
    valid_statuses = ['pending', 'reviewing', 'reviewed', 'approved', 'rejected', 'archived']
    if new_status not in valid_statuses:
        return jsonify({'code': 400, 'message': f'无效状态，可选: {valid_statuses}'})

    case = CaseInfo.query.filter_by(case_id=case_id).first()
    if not case:
        return jsonify({'code': 400, 'message': '案件不存在'})

    old_status = case.status
    case.status = new_status
    db.session.commit()
    add_log(request.user.get('username', ''), '案件管理', f'案件{case_id}状态从{old_status}变更为{new_status}', 'info')
    return jsonify({'code': 200, 'message': '状态更新成功'})


@case_bp.route('/batch-delete', methods=['POST'])
@login_required
def batch_delete():
    """批量删除案件"""
    data = request.get_json()
    case_ids = data.get('caseIds', [])
    if not case_ids:
        return jsonify({'code': 400, 'message': '请选择要删除的案件'})

    count = 0
    for cid in case_ids:
        case = CaseInfo.query.filter_by(case_id=cid).first()
        if case:
            RiskResult.query.filter_by(case_id=cid).delete()
            db.session.delete(case)
            count += 1

    db.session.commit()
    add_log(request.user.get('username', ''), '案件管理', f'批量删除 {count} 条案件', 'warning')
    return jsonify({'code': 200, 'message': f'成功删除 {count} 条案件'})


@case_bp.route('/batch-status', methods=['POST'])
@login_required
def batch_update_status():
    """批量更新案件状态（批量通过/拒赔）"""
    data = request.get_json()
    case_ids = data.get('caseIds', [])
    new_status = data.get('status', '')
    review_result = data.get('reviewResult', '')

    if not case_ids:
        return jsonify({'code': 400, 'message': '请选择案件'})

    valid_statuses = ['approved', 'rejected', 'archived', 'pending']
    if new_status not in valid_statuses:
        return jsonify({'code': 400, 'message': f'无效状态，可选: {valid_statuses}'})

    count = 0
    for cid in case_ids:
        case = CaseInfo.query.filter_by(case_id=cid).first()
        if case:
            case.status = new_status
            # 同步更新审核结果
            if review_result:
                risk_result = RiskResult.query.filter_by(case_id=cid).first()
                if risk_result:
                    risk_result.review_result = review_result
                    risk_result.reviewer = request.user.get('username', '')
                    risk_result.review_time = datetime.now()
            count += 1

    db.session.commit()
    action_name = {'approved': '通过', 'rejected': '拒赔', 'archived': '归档', 'pending': '重置为待预测'}
    add_log(request.user.get('username', ''), '审核审批',
            f'批量{action_name.get(new_status, "更新")} {count} 条案件', 'info')
    return jsonify({'code': 200, 'message': f'批量操作完成，共处理 {count} 条案件'})
