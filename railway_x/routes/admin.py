from flask import Blueprint, render_template, redirect, url_for, flash, request, abort, jsonify
from flask_login import login_required, current_user
from sqlalchemy import func
from railway_x.models import db, User, SearchHistory, Notice, APIConfig

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.before_request
@login_required
def restrict_to_admin():
    if not current_user.is_admin:
        abort(403)

@admin_bp.route('/')
def dashboard():
    # Gather analytics metrics
    total_users = User.query.count()
    total_searches = SearchHistory.query.count()
    
    # Searches by category to build charts
    stats_raw = db.session.query(
        SearchHistory.search_type, func.count(SearchHistory.id)
    ).group_by(SearchHistory.search_type).all()
    
    stats = {item[0]: item[1] for item in stats_raw}
    
    # List all users
    users = User.query.all()
    
    # List notices
    notices = Notice.query.order_by(Notice.created_at.desc()).all()
    
    # Fetch API configs
    api_configs = APIConfig.query.all()
    api_mode = APIConfig.query.filter_by(key='API_MODE').first()
    api_key = APIConfig.query.filter_by(key='RAPIDAPI_KEY').first()
    
    # Calculate mock traffic data points for Chart.js
    mock_traffic = [24, 45, 62, 51, 89, 73, 110, 95, 120, 140, 105, 130]

    return render_template(
        'admin/dashboard.html',
        total_users=total_users,
        total_searches=total_searches,
        users=users,
        notices=notices,
        api_configs=api_configs,
        api_mode=api_mode.value if api_mode else 'MOCK',
        api_key=api_key.value if api_key else '',
        stats=stats,
        mock_traffic=mock_traffic
    )

@admin_bp.route('/users/<int:user_id>/delete', methods=['POST'])
def delete_user(user_id):
    if user_id == current_user.id:
        flash('You cannot delete your own account.', 'error')
        return redirect(url_for('admin.dashboard'))
        
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash(f"User {user.username} deleted successfully.", 'success')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/users/<int:user_id>/toggle-admin', methods=['POST'])
def toggle_admin(user_id):
    if user_id == current_user.id:
        flash('You cannot revoke your own admin rights.', 'error')
        return redirect(url_for('admin.dashboard'))
        
    user = User.query.get_or_404(user_id)
    user.is_admin = not user.is_admin
    db.session.commit()
    flash(f"Admin privileges updated for {user.username}.", 'success')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/api-config', methods=['POST'])
def update_api_config():
    mode = request.form.get('api_mode')
    key = request.form.get('api_key')
    
    if mode not in ['MOCK', 'LIVE']:
        flash('Invalid API Mode.', 'error')
        return redirect(url_for('admin.dashboard'))
        
    # Update config entries
    mode_config = APIConfig.query.filter_by(key='API_MODE').first()
    if not mode_config:
        mode_config = APIConfig(key='API_MODE', value=mode)
        db.session.add(mode_config)
    else:
        mode_config.value = mode
        
    key_config = APIConfig.query.filter_by(key='RAPIDAPI_KEY').first()
    if not key_config:
        key_config = APIConfig(key='RAPIDAPI_KEY', value=key)
        db.session.add(key_config)
    else:
        key_config.value = key
        
    # Also push to environment variables dynamically so client reflects changes immediately
    import os
    os.environ['API_MODE'] = mode
    os.environ['RAPIDAPI_KEY'] = key
    
    db.session.commit()
    flash('API configuration updated successfully.', 'success')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/notices/add', methods=['POST'])
def add_notice():
    title = request.form.get('title')
    content = request.form.get('content')
    
    if not title or not content:
        flash('Notice title and content are required.', 'error')
        return redirect(url_for('admin.dashboard'))
        
    notice = Notice(title=title, content=content, is_active=True)
    db.session.add(notice)
    db.session.commit()
    flash('New notice published.', 'success')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/notices/toggle/<int:notice_id>', methods=['POST'])
def toggle_notice(notice_id):
    notice = Notice.query.get_or_404(notice_id)
    notice.is_active = not notice.is_active
    db.session.commit()
    flash('Notice active state toggled.', 'success')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/notices/delete/<int:notice_id>', methods=['POST'])
def delete_notice(notice_id):
    notice = Notice.query.get_or_404(notice_id)
    db.session.delete(notice)
    db.session.commit()
    flash('Notice deleted.', 'success')
    return redirect(url_for('admin.dashboard'))
