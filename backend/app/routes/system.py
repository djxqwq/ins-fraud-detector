from flask import Blueprint, request, jsonify
from app.utils.auth import login_required

system_bp = Blueprint('system', __name__)

@system_bp.route('/logs', methods=['GET'])
@login_required
def get_logs():
    # 模拟系统日志
    logs = [
        {'id': 1, 'time': '2024-01-15 10:30:00', 'user': 'admin', 'module': '系统', 'action': '登录系统', 'level': 'info'},
        {'id': 2, 'time': '2024-01-15 10:35:00', 'user': 'admin', 'module': '案件管理', 'action': '批量导入案件', 'level': 'info'},
        {'id': 3, 'time': '2024-01-15 11:00:00', 'user': 'reviewer1', 'module': '风控预测', 'action': '执行案件预测', 'level': 'info'},
        {'id': 4, 'time': '2024-01-15 14:00:00', 'user': 'admin', 'module': '用户管理', 'action': '新增用户reviewer2', 'level': 'info'},
        {'id': 5, 'time': '2024-01-15 15:30:00', 'user': 'reviewer1', 'module': '审核审批', 'action': '审核通过CASE000001', 'level': 'info'},
    ]
    return jsonify({'code': 200, 'data': logs})

@system_bp.route('/config', methods=['GET'])
@login_required
def get_config():
    config = {
        'model': {'name': 'XGBoost风控模型', 'version': 'v1.0', 'status': 'active'},
        'threshold': {'high': 0.7, 'medium': 0.4, 'low': 0.2},
        'system': {'maxImportSize': '10MB', 'sessionTimeout': '30min', 'logRetention': '90天'}
    }
    return jsonify({'code': 200, 'data': config})

@system_bp.route('/config', methods=['PUT'])
@login_required
def update_config():
    return jsonify({'code': 200, 'message': '配置已保存'})
