from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import User, Role, SystemSetting
from . import bp
from functools import wraps

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_admin():
            flash('需要管理员权限')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@bp.route('/')
@login_required
@admin_required
def index():
    return render_template('admin/index.html')

@bp.route('/users')
@login_required
@admin_required
def users():
    users = User.query.all()
    return render_template('admin/users.html', users=users)

@bp.route('/settings', methods=['GET', 'POST'])
@login_required
@admin_required
def settings():
    if request.method == 'POST':
        app_name = request.form.get('app_name')
        # app_logo = request.form.get('app_logo') # File upload logic can be added later
        
        setting_name = SystemSetting.query.filter_by(key='app_name').first()
        if not setting_name:
            setting_name = SystemSetting(key='app_name')
            db.session.add(setting_name)
        setting_name.value = app_name
        db.session.commit()
        flash('设置已更新')
        
    app_name = SystemSetting.get_value('app_name', '政企智能舆情分析报告生成智能体应用系统')
    return render_template('admin/settings.html', app_name=app_name)