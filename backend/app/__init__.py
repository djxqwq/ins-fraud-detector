from flask import Flask
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import os

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)

    # 配置
    app.config['SECRET_KEY'] = 'ins-fraud-detector-secret-key-2024'
    # 使用SQLite，数据库文件放在backend目录下
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(base_dir, "data.db")}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

    db.init_app(app)
    CORS(app, supports_credentials=True)

    # 注册蓝图
    from app.routes.user import user_bp
    from app.routes.case import case_bp
    from app.routes.predict import predict_bp
    from app.routes.review import review_bp
    from app.routes.stats import stats_bp
    from app.routes.ai import ai_bp
    from app.routes.system import system_bp

    app.register_blueprint(user_bp, url_prefix='/api/user')
    app.register_blueprint(case_bp, url_prefix='/api/case')
    app.register_blueprint(predict_bp, url_prefix='/api/predict')
    app.register_blueprint(review_bp, url_prefix='/api/review')
    app.register_blueprint(stats_bp, url_prefix='/api/stats')
    app.register_blueprint(ai_bp, url_prefix='/api/ai')
    app.register_blueprint(system_bp, url_prefix='/api/system')

    with app.app_context():
        db.create_all()
        init_admin()

    return app

def init_admin():
    from app.models.user import UserInfo
    from app.utils.auth import hash_password
    admin = UserInfo.query.filter_by(username='admin').first()
    if not admin:
        admin = UserInfo(
            username='admin',
            password=hash_password('admin123'),
            real_name='系统管理员',
            role='superadmin',
            status=1
        )
        db.session.add(admin)
        db.session.commit()
