import jwt
import functools
import hashlib
from flask import request, jsonify

SECRET_KEY = 'ins-fraud-detector-secret-key-2024'

def hash_password(password):
    """SHA256哈希密码"""
    return hashlib.sha256((password + SECRET_KEY).encode('utf-8')).hexdigest()

def create_token(user_id, username, role):
    payload = {
        'user_id': user_id,
        'username': username,
        'role': role
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm='HS256')
    return token

def verify_token(token):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def login_required(f):
    @functools.wraps(f)
    def wrapper(*args, **kwargs):
        token = request.headers.get('Authorization', '')
        if token.startswith('Bearer '):
            token = token[7:]
        if not token:
            return jsonify({'code': 401, 'message': '未登录'}), 401
        payload = verify_token(token)
        if not payload:
            return jsonify({'code': 401, 'message': '登录已过期'}), 401
        request.user = payload
        return f(*args, **kwargs)
    return wrapper
