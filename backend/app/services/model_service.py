import pickle
import os
import time
import numpy as np
import pandas as pd
from app import db

# 模型特征列表（23个特征）
FEATURE_NAMES = [
    'APP_AMT', 'SUB_AMT', 'ORG_INSUR_INVOICE_IND_未知', 'PROV_CODE', 'FX_RATE',
    'INVOICE_CNT', 'BEN_SPEND', 'CL_SOCIAL_PAY_AMT', 'TOTAL_RECEIPT_AMT',
    'PAY_AMT_USD', 'COPAY_PCT', 'ORG_PRES_AMT_VALUE', 'NO_OF_YR',
    'PROV_LEVEL_三级', 'MBR_TYPE_Child', 'PROV_LEVEL_二级', 'MBR_FIRST_NAME_X',
    'CL_OWNER_PAY_AMT', 'INSUR_INVOICE_IND_N', 'CL_SELF_CAT_PAY_AMT',
    'DED_AMT', 'PAYEE_FIRST_NAME_C', 'CL_LINE_NO'
]

_model = None
_model_path = None

def _get_threshold(key, default):
    """从系统配置获取阈值"""
    try:
        from app.models.user import SystemConfig
        cfg = SystemConfig.query.filter_by(key=key).first()
        return float(cfg.value) if cfg else default
    except:
        return default

def get_model():
    global _model, _model_path
    if _model is not None:
        return _model
    # 查找模型文件 - 从 backend/app/services/model_service.py 向上4层到项目根目录
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    possible_paths = [
        os.path.join(base_dir, '模型.pkl'),
        os.path.join(base_dir, 'xgb_model.pkl'),
    ]
    for p in possible_paths:
        if os.path.exists(p):
            _model_path = p
            break
    if _model_path and os.path.exists(_model_path):
        _model = pickle.load(open(_model_path, 'rb'))
    return _model

def reload_model():
    """重新加载模型（用于上传新模型后）"""
    global _model, _model_path
    _model = None
    _model_path = None
    return get_model()

def reload_model_with_path(filepath):
    """用指定路径重新加载模型"""
    global _model, _model_path
    _model = None
    _model_path = filepath
    if os.path.exists(filepath):
        _model = pickle.load(open(filepath, 'rb'))
    return _model

def preprocess_case(case_data):
    """将案件数据转换为模型所需的23维特征向量"""
    features = {}

    # 直接映射的数值特征
    features['APP_AMT'] = float(case_data.get('app_amt', 0) or 0)
    features['SUB_AMT'] = float(case_data.get('sub_amt', 0) or 0)
    features['BEN_SPEND'] = float(case_data.get('ben_spend', 0) or 0)
    features['CL_SOCIAL_PAY_AMT'] = float(case_data.get('cl_social_pay_amt', 0) or 0)
    features['TOTAL_RECEIPT_AMT'] = float(case_data.get('total_receipt_amt', 0) or 0)
    features['PAY_AMT_USD'] = float(case_data.get('pay_amt_usd', 0) or 0)
    features['COPAY_PCT'] = float(case_data.get('copay_pct', 0) or 0)
    features['ORG_PRES_AMT_VALUE'] = float(case_data.get('org_pres_amt_value', 0) or 0)
    features['NO_OF_YR'] = float(case_data.get('no_of_yr', 0) or 0)
    features['CL_OWNER_PAY_AMT'] = float(case_data.get('cl_owner_pay_amt', 0) or 0)
    features['CL_SELF_CAT_PAY_AMT'] = float(case_data.get('cl_self_cat_pay_amt', 0) or 0)
    features['DED_AMT'] = float(case_data.get('ded_amt', 0) or 0)
    features['CL_LINE_NO'] = float(case_data.get('cl_line_no', 0) or 0)
    features['FX_RATE'] = float(case_data.get('fx_rate', 1) or 1)
    features['INVOICE_CNT'] = float(case_data.get('invoice_cnt', 0) or 0)

    # PROV_CODE -> 数值编码
    prov_code = str(case_data.get('prov_code', '') or '')
    features['PROV_CODE'] = hash(prov_code) % 10000 if prov_code else 0

    # 独热编码特征
    prov_level = str(case_data.get('prov_level', '') or '')
    features['PROV_LEVEL_三级'] = 1.0 if '三级' in prov_level else 0.0
    features['PROV_LEVEL_二级'] = 1.0 if '二级' in prov_level else 0.0

    mbr_type = str(case_data.get('mbr_type', '') or '')
    features['MBR_TYPE_Child'] = 1.0 if 'child' in mbr_type.lower() else 0.0

    mbr_first_name = str(case_data.get('mbr_first_name', '') or '')
    features['MBR_FIRST_NAME_X'] = 1.0 if mbr_first_name.upper() == 'X' else 0.0

    insur_invoice_ind = str(case_data.get('insur_invoice_ind', '') or '')
    features['INSUR_INVOICE_IND_N'] = 1.0 if insur_invoice_ind.upper() == 'N' else 0.0

    org_insur = str(case_data.get('org_insur_invoice_ind', '') or '')
    features['ORG_INSUR_INVOICE_IND_未知'] = 1.0 if org_insur in ('', 'nan', 'None', '未知') else 0.0

    payee_first_name = str(case_data.get('payee_first_name', '') or '')
    features['PAYEE_FIRST_NAME_C'] = 1.0 if payee_first_name.upper() == 'C' else 0.0

    return [features[name] for name in FEATURE_NAMES]

def predict_single(case_data):
    """单条预测，返回四级风险等级"""
    model = get_model()
    if model is None:
        return {'error': '模型未加载'}

    feature_vector = preprocess_case(case_data)
    X = np.array([feature_vector])

    start = time.time()
    pred = model.predict(X)[0]
    proba = model.predict_proba(X)[0]
    elapsed = int((time.time() - start) * 1000)

    # 二分类概率 -> 四级风险（使用系统配置阈值）
    fraud_prob = float(proba[1]) if len(proba) > 1 else float(proba[0])
    low_thresh = _get_threshold('lowThreshold', 0.3)
    high_thresh = _get_threshold('highThreshold', 0.7)
    if pred == 0:
        risk_level = 0 if fraud_prob < low_thresh else 1  # 正常 / 低风险
    else:
        risk_level = 2 if fraud_prob < high_thresh else 3  # 中风险 / 高风险

    # 获取当前活跃模型版本
    model_version = 'XGBoost v1.0'
    try:
        from app.models.user import ModelVersion
        active_mv = ModelVersion.query.filter_by(status='active').first()
        if active_mv:
            model_version = f'{active_mv.name} {active_mv.version}'
    except:
        pass

    return {
        'riskLevel': risk_level,
        'probability': fraud_prob,
        'predictTime': max(elapsed, 1),
        'modelVersion': model_version
    }

def get_feature_importance():
    """获取特征重要性"""
    model = get_model()
    if model is None:
        return []
    importances = model.feature_importances_
    result = []
    for i, name in enumerate(FEATURE_NAMES):
        result.append({'feature': name, 'importance': float(importances[i])})
    result.sort(key=lambda x: x['importance'], reverse=True)
    return result
