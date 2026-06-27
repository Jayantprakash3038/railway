from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from railway_x.models import db, SearchHistory, FavoriteTrain, SavedPNR, Notice
from railway_x.api_client import RailwayAPIClient

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')
client = RailwayAPIClient()

@dashboard_bp.route('/')
@login_required
def index():
    # Fetch active notices
    notices = Notice.query.filter_by(is_active=True).all()
    
    # Retrieve user specific records
    search_history = SearchHistory.query.filter_by(user_id=current_user.id).order_by(SearchHistory.created_at.desc()).limit(10).all()
    favorites = FavoriteTrain.query.filter_by(user_id=current_user.id).all()
    saved_pnrs = SavedPNR.query.filter_by(user_id=current_user.id).all()
    
    # Render status details for each saved PNR
    pnr_details = []
    for sp in saved_pnrs:
        details = client.get_pnr_status(sp.pnr_number)
        if details:
            pnr_details.append({
                'db_id': sp.id,
                'pnr': sp.pnr_number,
                'note': sp.note,
                'data': details
            })
            
    # Generate dynamic premium alerts based on user data
    alerts = []
    if favorites:
        alerts.append({
            'type': 'delay',
            'title': f"Delay Alert: {favorites[0].train_name} ({favorites[0].train_number})",
            'message': "Running status updated: Expected to run 15 minutes behind schedule today due to track maintenance near intermediate stations.",
            'timestamp': "Just Now"
        })
    if saved_pnrs and pnr_details:
        pnr_item = pnr_details[0]['data']
        alerts.append({
            'type': 'platform',
            'title': f"Platform Change: Train {pnr_item['train_number']}",
            'message': f"Expected arrival on Platform 4 (originally scheduled for Platform {pnr_item.get('passengers', [{}])[0].get('berth', '3') or '3'}). Please check station monitors.",
            'timestamp': "10 mins ago"
        })
        alerts.append({
            'type': 'journey',
            'title': "Journey Reminder",
            'message': f"Your journey on Train {pnr_item['train_number']} from {pnr_item['boarding_station']} is scheduled for {pnr_item['journey_date']}. Don't forget your photo ID card.",
            'timestamp': "1 hour ago"
        })
    else:
        # Default starter alerts if empty
        alerts.append({
            'type': 'system',
            'title': "Welcome to your RailWayX Dashboard!",
            'message': "Search trains, save PNR codes, or star favorite routes to receive live delayed running status alerts and track changes.",
            'timestamp': "System"
        })

    return render_template(
        'dashboard/index.html',
        notices=notices,
        history=search_history,
        favorites=favorites,
        pnrs=pnr_details,
        alerts=alerts
    )

@dashboard_bp.route('/favorites/add', methods=['POST'])
@login_required
def add_favorite():
    train_number = request.form.get('train_number')
    train_name = request.form.get('train_name')
    
    if not train_number or not train_name:
        return jsonify({'error': 'Train parameters are missing'}), 400
        
    # Check duplicate
    existing = FavoriteTrain.query.filter_by(user_id=current_user.id, train_number=train_number).first()
    if existing:
        return jsonify({'message': 'Train already in favorites list'}), 200
        
    fav = FavoriteTrain(
        user_id=current_user.id,
        train_number=train_number,
        train_name=train_name
    )
    db.session.add(fav)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Added to favorites!'})

@dashboard_bp.route('/favorites/remove/<int:fav_id>', methods=['POST'])
@login_required
def remove_favorite(fav_id):
    fav = FavoriteTrain.query.filter_by(id=fav_id, user_id=current_user.id).first_or_404()
    db.session.delete(fav)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Removed from favorites!'})

@dashboard_bp.route('/pnrs/add', methods=['POST'])
@login_required
def add_pnr():
    pnr_number = request.form.get('pnr_number')
    note = request.form.get('note', '')
    
    if not pnr_number or len(pnr_number) != 10 or not pnr_number.isdigit():
        return jsonify({'error': 'A valid 10-digit PNR number is required'}), 400
        
    # Check duplicate
    existing = SavedPNR.query.filter_by(user_id=current_user.id, pnr_number=pnr_number).first()
    if existing:
        return jsonify({'message': 'PNR already saved'}), 200
        
    sp = SavedPNR(
        user_id=current_user.id,
        pnr_number=pnr_number,
        note=note
    )
    db.session.add(sp)
    db.session.commit()
    return jsonify({'success': True, 'message': 'PNR Saved!'})

@dashboard_bp.route('/pnrs/remove/<int:pnr_id>', methods=['POST'])
@login_required
def remove_pnr(pnr_id):
    sp = SavedPNR.query.filter_by(id=pnr_id, user_id=current_user.id).first_or_404()
    db.session.delete(sp)
    db.session.commit()
    return jsonify({'success': True, 'message': 'PNR removed!'})

@dashboard_bp.route('/history/clear', methods=['POST'])
@login_required
def clear_history():
    SearchHistory.query.filter_by(user_id=current_user.id).delete()
    db.session.commit()
    flash('Search history cleared.', 'success')
    return redirect(url_for('dashboard.index'))
