from flask import Blueprint, request, jsonify
from app import db
from app.models.user import UserInfo
from app.utils.auth import create_token, login_required, hash_password
from app.utils.log import add_log
from datetime import datetime

user_bp = Blueprint('user', __name__)

@user_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username', '')
    password = data.get('password', '')
    ip = request.remote_addr or ''

    user = UserInfo.query.filter_by(username=username).first()
    if not user:
        add_log(username, '登录', f'登录失败，账号不存在', 'warning', ip)
        return jsonify({'code': 400, 'message': '账号或密码错误'})

    if user.password != hash_password(password):
        add_log(username, '登录', '登录失败，密码错误', 'warning', ip)
        return jsonify({'code': 400, 'message': '账号或密码错误'})

    if user.status == 0:
        add_log(username, '登录', '登录失败，账号待审核', 'warning', ip)
        return jsonify({'code': 400, 'message': '账号正在审核中，请等待管理员审批'})

    # 登录成功
    user.last_login = datetime.now()
    db.session.commit()

    token = create_token(user.id, user.username, user.role)
    add_log(username, '登录', '登录成功', 'info', ip)
    return jsonify({
        'code': 200,
        'message': '登录成功',
        'data': {
            'token': token,
            'user': user.to_dict()
        }
    })

@user_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username', '')
    password = data.get('password', '')
    real_name = data.get('realName', '')

    if not username or not password:
        return jsonify({'code': 400, 'message': '账号和密码不能为空'})
    if len(password) < 6:
        return jsonify({'code': 400, 'message': '密码长度不能少于 6 位'})

    if UserInfo.query.filter_by(username=username).first():
        return jsonify({'code': 400, 'message': '账号已存在'})

    # 新注册用户状态为 0（待审核），需要管理员审批后才能登录
    user = UserInfo(username=username, password=hash_password(password), real_name=real_name, role='reviewer', status=0)
    db.session.add(user)
    db.session.commit()
    add_log(username, '登录', f'注册新账号，等待审核', 'info')
    return jsonify({'code': 200, 'message': '注册成功，请等待管理员审核'})

@user_bp.route('/info', methods=['GET'])
@login_required
def get_info():
    user = UserInfo.query.get(request.user['user_id'])
    if not user:
        return jsonify({'code': 400, 'message': '用户不存在'})
    return jsonify({'code': 200, 'data': user.to_dict()})

@user_bp.route('/list', methods=['GET'])
@login_required
def get_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('pageSize', 50))
    keyword = request.args.get('keyword', '')
    role = request.args.get('role', '')
    query = UserInfo.query
    if keyword:
        query = query.filter(
            db.or_(UserInfo.username.contains(keyword), UserInfo.real_name.contains(keyword))
        )
    if role:
        query = query.filter_by(role=role)
    total = query.count()
    users = query.order_by(UserInfo.create_time.desc()).offset((page-1)*page_size).limit(page_size).all()
    return jsonify({'code': 200, 'data': {'list': [u.to_dict() for u in users], 'total': total}})

@user_bp.route('/update', methods=['PUT'])
@login_required
def update_user():
    data = request.get_json()
    user = UserInfo.query.get(data.get('id'))
    if not user:
        return jsonify({'code': 400, 'message': '用户不存在'})
    if 'realName' in data:
        user.real_name = data['realName']
    if 'role' in data:
        user.role = data['role']
    if 'status' in data:
        user.status = data['status']
    db.session.commit()
    add_log(request.user.get('username', ''), '用户管理', f'编辑用户 {user.username}', 'info')
    return jsonify({'code': 200, 'message': '更新成功'})

@user_bp.route('/delete/<int:id>', methods=['DELETE'])
@login_required
def delete_user(id):
    user = UserInfo.query.get(id)
    if not user:
        return jsonify({'code': 400, 'message': '用户不存在'})
    if user.username == 'admin':
        return jsonify({'code': 400, 'message': '不能删除超级管理员'})
    db.session.delete(user)
    db.session.commit()
    add_log(request.user.get('username', ''), '用户管理', f'删除用户 {user.username}', 'warning')
    return jsonify({'code': 200, 'message': '删除成功'})
