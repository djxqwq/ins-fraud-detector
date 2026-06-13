from flask import Blueprint, request, jsonify
from app import db
from app.models.user import UserInfo
from app.utils.auth import create_token, login_required

user_bp = Blueprint('user', __name__)

@user_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username', '')
    password = data.get('password', '')

    user = UserInfo.query.filter_by(username=username).first()
    if not user or user.password != password:
        return jsonify({'code': 400, 'message': '账号或密码错误'})
    if user.status == 0:
        return jsonify({'code': 400, 'message': '账号已被禁用'})

    token = create_token(user.id, user.username, user.role)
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

    if UserInfo.query.filter_by(username=username).first():
        return jsonify({'code': 400, 'message': '账号已存在'})

    user = UserInfo(username=username, password=password, real_name=real_name, role='reviewer', status=1)
    db.session.add(user)
    db.session.commit()
    return jsonify({'code': 200, 'message': '注册成功'})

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
    keyword = request.args.get('keyword', '')
    role = request.args.get('role', '')
    query = UserInfo.query
    if keyword:
        query = query.filter(
            db.or_(UserInfo.username.contains(keyword), UserInfo.real_name.contains(keyword))
        )
    if role:
        query = query.filter_by(role=role)
    users = query.all()
    return jsonify({'code': 200, 'data': [u.to_dict() for u in users]})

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
    return jsonify({'code': 200, 'message': '更新成功'})

@user_bp.route('/delete/<int:id>', methods=['DELETE'])
@login_required
def delete_user(id):
    user = UserInfo.query.get(id)
    if not user:
        return jsonify({'code': 400, 'message': '用户不存在'})
    db.session.delete(user)
    db.session.commit()
    return jsonify({'code': 200, 'message': '删除成功'})
