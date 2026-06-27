from flask import Blueprint, render_template, request, jsonify
from flask_login import current_user
from railway_x.api_client import RailwayAPIClient
from railway_x.ai_engine import process_ai_query
from railway_x.models import db, SearchHistory, Notice

main_bp = Blueprint('main', __name__)
client = RailwayAPIClient()

def log_search(search_type, params):
    # Log search queries for logged-in users to save database history
    if current_user.is_authenticated:
        history = SearchHistory(
            user_id=current_user.id,
            search_type=search_type
        )
        history.params_dict = params
        db.session.add(history)
        db.session.commit()

@main_bp.route('/')
def index():
    # Fetch active notice for homepage
    notices = Notice.query.filter_by(is_active=True).order_by(Notice.created_at.desc()).all()
    return render_template('index.html', notices=notices)

@main_bp.route('/api/pnr/<pnr>')
def api_pnr(pnr):
    log_search('PNR', {'pnr': pnr})
    result = client.get_pnr_status(pnr)
    if not result:
        return jsonify({'error': 'Invalid 10-digit PNR number or record not found'}), 404
    return jsonify(result)

@main_bp.route('/api/live-status/<train_no>')
def api_live_status(train_no):
    log_search('LIVE_STATUS', {'train_number': train_no})
    result = client.get_live_train_status(train_no)
    if not result:
        return jsonify({'error': 'Train not found'}), 404
    return jsonify(result)

@main_bp.route('/api/trains-between')
def api_trains_between():
    source = request.args.get('source', '').upper()
    destination = request.args.get('destination', '').upper()
    date = request.args.get('date', '')
    
    if not source or not destination:
        return jsonify({'error': 'Source and destination stations are required'}), 400
        
    log_search('TRAINS_BETWEEN', {'source': source, 'destination': destination, 'date': date})
    result = client.get_train_between_stations(source, destination, date)
    return jsonify(result)

@main_bp.route('/api/seats')
def api_seats():
    train_no = request.args.get('train_no', '')
    date = request.args.get('date', '')
    travel_class = request.args.get('travel_class', '')
    source = request.args.get('source', '').upper()
    destination = request.args.get('destination', '').upper()
    
    if not all([train_no, date, travel_class, source, destination]):
        return jsonify({'error': 'All fields (Train No, Date, Class, Source, Destination) are required'}), 400
        
    log_search('SEAT_AVAILABILITY', {
        'train_number': train_no,
        'date': date,
        'travel_class': travel_class,
        'source': source,
        'destination': destination
    })
    
    result = client.check_seat_availability(train_no, date, travel_class, source, destination)
    return jsonify(result)

@main_bp.route('/api/fare')
def api_fare():
    train_no = request.args.get('train_no', '')
    travel_class = request.args.get('travel_class', '')
    passenger_count = request.args.get('passenger_count', '1')
    
    if not train_no or not travel_class:
        return jsonify({'error': 'Train Number and Travel Class are required'}), 400
        
    log_search('FARE_CALCULATION', {
        'train_number': train_no,
        'travel_class': travel_class,
        'passenger_count': passenger_count
    })
    
    result = client.calculate_fare(train_no, travel_class, passenger_count)
    return jsonify(result)

@main_bp.route('/api/schedule/<train_no>')
def api_schedule(train_no):
    log_search('SCHEDULE', {'train_number': train_no})
    result = client.get_train_schedule(train_no)
    if not result:
        return jsonify({'error': 'Train Schedule not found'}), 404
    return jsonify(result)

@main_bp.route('/api/stations')
def api_stations():
    query = request.args.get('query', '')
    if not query:
        return jsonify([])
    result = client.search_stations(query)
    return jsonify(result)

@main_bp.route('/api/coach-position/<train_no>')
def api_coach_position(train_no):
    log_search('COACH_POSITION', {'train_number': train_no})
    result = client.get_coach_position(train_no)
    return jsonify(result)

@main_bp.route('/api/chatbot', methods=['POST'])
def api_chatbot():
    data = request.get_json() or {}
    message = data.get('message', '')
    if not message:
        return jsonify({'error': 'Empty query'}), 400
        
    reply = process_ai_query(message)
    return jsonify({'reply': reply})
