from flask import Blueprint, request, jsonify, send_file
from app import db
from app.models.user import OperationLog, SystemConfig, ModelVersion
from app.utils.auth import login_required
from app.utils.log import add_log
import pandas as pd
import io
import os
from datetime import datetime

system_bp = Blueprint('system', __name__)

@system_bp.route('/logs', methods=['GET'])
@login_required
def get_logs():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('pageSize', 20))
    keyword = request.args.get('keyword', '')
    level = request.args.get('level', '')

    query = OperationLog.query
    if keyword:
        query = query.filter(
            db.or_(OperationLog.username.contains(keyword), OperationLog.action.contains(keyword))
        )
    if level:
        query = query.filter_by(level=level)

    total = query.count()
    logs = query.order_by(OperationLog.create_time.desc())\
        .offset((page-1)*page_size).limit(page_size).all()

    return jsonify({
        'code': 200,
        'data': {
            'list': [l.to_dict() for l in logs],
            'total': total
        }
    })

@system_bp.route('/logs/export', methods=['GET'])
@login_required
def export_logs():
    logs = OperationLog.query.order_by(OperationLog.create_time.desc()).all()
    data = [l.to_dict() for l in logs]
    df = pd.DataFrame(data)
    output = io.BytesIO()
    df.to_excel(output, index=False)
    output.seek(0)
    add_log(request.user.get('username', ''), '系统配置', '导出操作日志', 'info')
    return send_file(output, download_name='operation_logs.xlsx', as_attachment=True)

def _get_config_value(key, default=''):
    cfg = SystemConfig.query.filter_by(key=key).first()
    return cfg.value if cfg else default

def _set_config_value(key, value):
    cfg = SystemConfig.query.filter_by(key=key).first()
    if cfg:
        cfg.value = value
    else:
        cfg = SystemConfig(key=key, value=value)
        db.session.add(cfg)

@system_bp.route('/config', methods=['GET'])
@login_required
def get_config():
    return jsonify({
        'code': 200,
        'data': {
            'lowThreshold': float(_get_config_value('lowThreshold', '0.2')),
            'midThreshold': float(_get_config_value('midThreshold', '0.5')),
            'highThreshold': float(_get_config_value('highThreshold', '0.8')),
            'maxFileSize': int(_get_config_value('maxFileSize', '10')),
            'alertFraudRate': int(_get_config_value('alertFraudRate', '20'))
        }
    })

@system_bp.route('/config', methods=['PUT'])
@login_required
def update_config():
    data = request.get_json()
    for key in ['lowThreshold', 'midThreshold', 'highThreshold', 'maxFileSize', 'alertFraudRate']:
        if key in data:
            _set_config_value(key, str(data[key]))
    db.session.commit()
    add_log(request.user.get('username', ''), '系统配置', '更新系统参数配置', 'info')
    return jsonify({'code': 200, 'message': '配置已保存'})

@system_bp.route('/models', methods=['GET'])
@login_required
def get_models():
    """获取模型列表（从数据库读取）"""
    models = ModelVersion.query.order_by(ModelVersion.create_time.desc()).all()
    if not models:
        # 如果没有记录，扫描项目根目录的 .pkl 文件自动注册
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        pkl_files = [f for f in os.listdir(base_dir) if f.endswith('.pkl')]
        for i, f in enumerate(pkl_files):
            filepath = os.path.join(base_dir, f)
            mtime = datetime.fromtimestamp(os.path.getmtime(filepath))
            version = f'v{len(models)+1}.0'
            mv = ModelVersion(
                name='XGBoost风控模型',
                version=version,
                file_path=filepath,
                status='active' if i == 0 else 'inactive',
                create_time=mtime
            )
            db.session.add(mv)
        db.session.commit()
        models = ModelVersion.query.order_by(ModelVersion.create_time.desc()).all()
    return jsonify({'code': 200, 'data': [m.to_dict() for m in models]})

@system_bp.route('/model/upload', methods=['POST'])
@login_required
def upload_model():
    file = request.files.get('file')
    if not file:
        return jsonify({'code': 400, 'message': '请上传模型文件'})

    if not file.filename.endswith('.pkl'):
        return jsonify({'code': 400, 'message': '只支持 .pkl 格式的模型文件'})

    # 保存文件到项目根目录
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    filename = '模型.pkl'
    filepath = os.path.join(base_dir, filename)
    file.save(filepath)

    # 将旧 active 模型设为 inactive
    ModelVersion.query.filter_by(status='active').update({'status': 'inactive'})

    # 注册新版本
    mtime = datetime.fromtimestamp(os.path.getmtime(filepath))
    # 计算版本号
    max_ver = ModelVersion.query.order_by(ModelVersion.id.desc()).first()
    next_num = (max_ver.id + 1) if max_ver else 1
    new_model = ModelVersion(
        name='XGBoost风控模型',
        version=f'v{next_num}.0',
        file_path=filepath,
        status='active',
        create_time=mtime
    )
    db.session.add(new_model)
    db.session.commit()

    # 重新加载模型
    from app.services.model_service import reload_model
    reload_model()

    add_log(request.user.get('username', ''), '系统配置', f'上传模型文件 {file.filename}', 'info')
    return jsonify({'code': 200, 'message': '模型上传成功', 'data': new_model.to_dict()})

@system_bp.route('/model/switch/<int:model_id>', methods=['PUT'])
@login_required
def switch_model(model_id):
    """切换模型版本"""
    model = ModelVersion.query.get(model_id)
    if not model:
        return jsonify({'code': 400, 'message': '模型版本不存在'})

    # 将当前 active 设为 inactive
    ModelVersion.query.filter_by(status='active').update({'status': 'inactive'})
    model.status = 'active'
    db.session.commit()

    # 如果模型文件存在，重新加载
    if model.file_path and os.path.exists(model.file_path):
        from app.services.model_service import reload_model_with_path
        reload_model_with_path(model.file_path)

    add_log(request.user.get('username', ''), '系统配置', f'切换模型版本 ID={model_id}', 'info')
    return jsonify({'code': 200, 'message': '模型切换成功'})
