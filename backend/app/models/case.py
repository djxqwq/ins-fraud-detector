from app import db
from datetime import datetime

class CaseInfo(db.Model):
    __tablename__ = 'case_info'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    case_id = db.Column(db.String(50), unique=True, nullable=False)
    # 原始数据字段（对应test.xlsx的关键列）
    cl_no = db.Column(db.String(50))
    line_no = db.Column(db.Float)
    incur_date_from = db.Column(db.String(20))
    incur_date_to = db.Column(db.String(20))
    ben_head = db.Column(db.String(50))
    diag_code = db.Column(db.String(50))
    diag_desc = db.Column(db.String(200))
    scma_oid_cl_line_status = db.Column(db.String(50))
    org_pres_amt = db.Column(db.String(50))
    org_pres_amt_value = db.Column(db.Float, default=0)
    app_amt = db.Column(db.Float, default=0)
    ben_spend = db.Column(db.Float, default=0)
    prov_code = db.Column(db.String(50))
    prov_name = db.Column(db.String(200))
    pay_date = db.Column(db.String(20))
    pay_amt = db.Column(db.String(50))
    pay_amt_usd = db.Column(db.Float, default=0)
    mbr_no = db.Column(db.String(50))
    sub_amt = db.Column(db.Float, default=0)
    cl_social_pay_amt = db.Column(db.Float, default=0)
    cl_owner_pay_amt = db.Column(db.Float, default=0)
    cl_self_cat_pay_amt = db.Column(db.Float, default=0)
    total_receipt_amt = db.Column(db.Float, default=0)
    copay_pct = db.Column(db.Float, default=0)
    ded_amt = db.Column(db.Float, default=0)
    no_of_yr = db.Column(db.Float, default=0)
    prov_level = db.Column(db.String(20))
    mbr_type = db.Column(db.String(20))
    mbr_first_name = db.Column(db.String(50))
    payee_first_name = db.Column(db.String(50))
    insur_invoice_ind = db.Column(db.String(10))
    org_insur_invoice_ind = db.Column(db.String(10))
    invoice_cnt = db.Column(db.Float, default=0)
    fx_rate = db.Column(db.Float, default=0)
    cl_line_no = db.Column(db.Float, default=0)
    pocy_plan_desc = db.Column(db.String(200))
    # 状态
    status = db.Column(db.String(20), default='pending')  # pending/predicted/reviewing/approved/rejected/archived
    creator = db.Column(db.String(50), default='system')
    create_time = db.Column(db.DateTime, default=datetime.now)

    # 关联风控结果
    risk_result = db.relationship('RiskResult', backref='case', uselist=False)

    def to_dict(self):
        risk_level = None
        probability = None
        if self.risk_result:
            risk_level = self.risk_result.risk_level
            probability = self.risk_result.probability
        return {
            'id': self.id,
            'caseId': self.case_id,
            'clNo': self.cl_no,
            'diagDesc': self.diag_desc,
            'provName': self.prov_name,
            'appAmt': self.app_amt,
            'payAmtUsd': self.pay_amt_usd,
            'benSpend': self.ben_spend,
            'status': self.status,
            'riskLevel': risk_level,
            'probability': probability,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else ''
        }


class RiskResult(db.Model):
    __tablename__ = 'risk_result'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    case_id = db.Column(db.String(50), db.ForeignKey('case_info.case_id'), unique=True)
    risk_level = db.Column(db.Integer, default=0)  # 0=正常 1=欺诈
    probability = db.Column(db.Float, default=0.0)
    model_version = db.Column(db.String(50), default='XGBoost v1.0')
    ai_report = db.Column(db.Text, default='')
    reviewer = db.Column(db.String(50), default='')
    review_comment = db.Column(db.Text, default='')
    review_result = db.Column(db.String(20), default='')  # approved/rejected
    review_time = db.Column(db.DateTime, nullable=True)
    predict_time = db.Column(db.Integer, default=0)  # 预测耗时ms
    create_time = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'caseId': self.case_id,
            'riskLevel': self.risk_level,
            'probability': self.probability,
            'modelVersion': self.model_version,
            'aiReport': self.ai_report,
            'reviewer': self.reviewer,
            'reviewComment': self.review_comment,
            'reviewResult': self.review_result,
            'reviewTime': self.review_time.strftime('%Y-%m-%d %H:%M:%S') if self.review_time else '',
            'predictTime': self.predict_time,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else ''
        }
