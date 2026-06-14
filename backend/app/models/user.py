from app import db
from datetime import datetime

class UserInfo(db.Model):
    __tablename__ = 'user_info'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)
    real_name = db.Column(db.String(50), default='')
    role = db.Column(db.String(20), default='reviewer')  # reviewer/admin/superadmin
    status = db.Column(db.Integer, default=1)  # 1=启用 0=禁用
    # 登录安全字段
    login_fail_count = db.Column(db.Integer, default=0)  # 连续登录失败次数
    lock_until = db.Column(db.DateTime, nullable=True)  # 锁定截止时间
    last_login = db.Column(db.DateTime, nullable=True)  # 最后登录时间
    create_time = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'realName': self.real_name,
            'role': self.role,
            'status': self.status,
            'lastLogin': self.last_login.strftime('%Y-%m-%d %H:%M:%S') if self.last_login else '',
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else ''
        }


class SystemConfig(db.Model):
    __tablename__ = 'system_config'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    key = db.Column(db.String(100), unique=True, nullable=False)
    value = db.Column(db.Text, default='')
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    def to_dict(self):
        return {'key': self.key, 'value': self.value}


class ModelVersion(db.Model):
    __tablename__ = 'model_version'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), default='')
    version = db.Column(db.String(50), default='')
    file_path = db.Column(db.String(256), default='')
    accuracy = db.Column(db.String(20), default='')
    status = db.Column(db.String(20), default='inactive')  # active / inactive
    create_time = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'version': self.version,
            'file': self.file_path,
            'accuracy': self.accuracy,
            'status': self.status,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else ''
        }


class OperationLog(db.Model):
    __tablename__ = 'operation_log'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), default='')
    module = db.Column(db.String(50), default='')  # 模块：登录/案件管理/风控预测/审核审批/用户管理/系统配置
    action = db.Column(db.String(200), default='')  # 操作描述
    level = db.Column(db.String(20), default='info')  # info/warning/error
    ip = db.Column(db.String(50), default='')
    create_time = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else '',
            'user': self.username,
            'module': self.module,
            'action': self.action,
            'level': self.level,
            'ip': self.ip
        }
