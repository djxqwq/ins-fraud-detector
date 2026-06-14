from app import db
from app.models.user import OperationLog

def add_log(username, module, action, level='info', ip=''):
    """记录操作日志"""
    log = OperationLog(
        username=username or 'anonymous',
        module=module,
        action=action,
        level=level,
        ip=ip
    )
    db.session.add(log)
    db.session.commit()
