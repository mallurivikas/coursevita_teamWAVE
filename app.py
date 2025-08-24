from flask import Flask, request, jsonify, render_template, redirect, session
from flask_cors import CORS
from datetime import datetime, timedelta
import json
import os

# File to store events persistently
EVENTS_FILE = 'events_data.json'

# Load events from file
def load_events():
    if os.path.exists(EVENTS_FILE):
        try:
            with open(EVENTS_FILE, 'r') as f:
                return json.load(f)
        except:
            return []
    return []

# Save events to file
def save_events(events_data):
    with open(EVENTS_FILE, 'w') as f:
        json.dump(events_data, f, indent=2)

# In-memory storage for ticket bookings (in production, use a database)
ticket_bookings = []
live_sales_data = {
    'total_sales': 0,
    'total_revenue': 0,
    'recent_bookings': []
}

app = Flask(__name__, template_folder='../templates', static_folder='../static')
app.secret_key = 'your-secret-key-here'  # Change this in production
CORS(app)

# Load events data
events = load_events()

# If no events exist, create some sample data
if not events:
    events = [
        {
            'id': 1,
            'title': 'Tech Conference 2024',
            'description': 'Annual technology conference featuring the latest innovations',
            'date': '2024-03-15',
            'time': '09:00',
            'location': 'Convention Center, Jakarta',
            'capacity': 500,
            'ticketPrice': 250000,
            'currency': 'INR',
            'image': '/static/images/tech-conference.jpg',
            'attendees': 0,
            'status': 'upcoming',
            'created_at': datetime.now().isoformat()
        },
        {
            'id': 2,
            'title': 'Music Festival',
            'description': 'Three-day music festival with international artists',
            'date': '2024-04-20',
            'time': '18:00',
            'location': 'City Park, Jakarta',
            'capacity': 1000,
            'ticketPrice': 450000,
            'currency': 'INR',
            'image': '/static/images/music-festival.jpg',
            'attendees': 0,
            'status': 'upcoming',
            'created_at': datetime.now().isoformat()
        }
    ]
    save_events(events)

@app.route('/', methods=['GET'])
def home():
    """Serve the home page with login"""
    return render_template('home.html')

@app.route('/login', methods=['POST'])
def login():
    """Handle login authentication"""
    data = request.get_json()
    
    # Simple authentication (replace with real authentication in production)
    # Accept multiple valid credentials for testing
    valid_credentials = [
        {'email': 'admin@eventpro.com', 'password': 'admin123'},
        {'email': 'admin@gmail.com', 'password': 'admin'},
        {'email': 'test@test.com', 'password': 'test123'},
        {'email': 'demo@demo.com', 'password': 'demo'}
    ]
    
    user_email = data.get('email', '').lower()
    user_password = data.get('password', '')
    
    # Check if credentials match any valid combination
    for creds in valid_credentials:
        if user_email == creds['email'].lower() and user_password == creds['password']:
            session['logged_in'] = True
            session['user_email'] = user_email
            return jsonify({'success': True})
    
    return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

@app.route('/dashboard')
def dashboard():
    """Redirect dashboard to events page"""
    return redirect('/events')

@app.route('/events')
def events_list():
    """Events list page"""
    return render_template('events.html', events=events)

@app.route('/profile')
def profile():
    """Profile page"""
    return render_template('profile.html')

@app.route('/logout')
def logout():
    """Logout and redirect to home"""
    session.clear()
    return redirect('/')

@app.route('/events/<int:event_id>/pre-event')
def event_pre_analytics(event_id):
    """Pre-event analytics page"""
    event = next((e for e in events if e['id'] == event_id), None)
    if not event:
        return redirect('/events')
    
    return render_template('event_pre_analytics.html', 
                         event_id=event_id, 
                         event_title=event['title'],
                         event_status=event['status'],
                         event=event)

@app.route('/events/<int:event_id>/engagement')
def event_engagement_analytics(event_id):
    """Event engagement analytics page"""
    event = next((e for e in events if e['id'] == event_id), None)
    if not event:
        return redirect('/events')
    
    return render_template('event_engagement.html', 
                         event_id=event_id, 
                         event_title=event['title'],
                         event_status=event['status'],
                         event=event)

@app.route('/events/<int:event_id>/post-event')
def event_post_analytics(event_id):
    """Post-event analytics page"""
    event = next((e for e in events if e['id'] == event_id), None)
    if not event:
        return redirect('/events')
    
    return render_template('event_post_analytics.html', 
                         event_id=event_id, 
                         event_title=event['title'],
                         event_status=event['status'],
                         event=event)

@app.route('/api/book-ticket', methods=['POST'])
def book_ticket():
    """API endpoint for booking tickets"""
    try:
        data = request.get_json()
        
        booking = {
            'id': len(ticket_bookings) + 1,
            'event_id': data.get('event_id'),
            'attendee_name': data.get('attendee_name'),
            'attendee_email': data.get('attendee_email'),
            'ticket_price': data.get('ticket_price', 250000),
            'currency': data.get('currency', 'INR'),
            'booking_time': datetime.now().isoformat(),
            'status': 'confirmed'
        }
        
        ticket_bookings.append(booking)
        
        # Update live sales data
        live_sales_data['total_sales'] += 1
        live_sales_data['total_revenue'] += booking['ticket_price']
        live_sales_data['recent_bookings'].insert(0, booking)
        
        # Keep only last 10 recent bookings
        if len(live_sales_data['recent_bookings']) > 10:
            live_sales_data['recent_bookings'] = live_sales_data['recent_bookings'][:10]
        
        return jsonify({'success': True, 'booking_id': booking['id']})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/create-event', methods=['POST'])
def create_event_api():
    """Create a new event"""
    try:
        data = request.get_json()
        
        # Generate new event ID
        new_id = max([e['id'] for e in events], default=0) + 1
        
        new_event = {
            'id': new_id,
            'title': data.get('title'),
            'description': data.get('description'),
            'date': data.get('date'),
            'time': data.get('time'),
            'location': data.get('location'),
            'capacity': int(data.get('capacity', 0)),
            'ticketPrice': int(data.get('ticketPrice', 0)),
            'currency': data.get('currency', 'INR'),
            'image': data.get('image', '/static/images/default-event.jpg'),
            'attendees': 0,
            'status': 'upcoming',
            'created_at': datetime.now().isoformat()
        }
        
        events.append(new_event)
        save_events(events)
        
        return jsonify({'success': True, 'event_id': new_id})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/live-sales')
def get_live_sales():
    """Get live sales data"""
    return jsonify(live_sales_data)

@app.route('/api/export-bookings')
def export_bookings():
    """Export booking data as CSV"""
    import csv
    import io
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['Booking ID', 'Event ID', 'Attendee Name', 'Email', 'Ticket Price', 'Currency', 'Booking Time', 'Status'])
    
    # Write data
    for booking in ticket_bookings:
        writer.writerow([
            booking['id'],
            booking['event_id'],
            booking['attendee_name'],
            booking['attendee_email'],
            booking['ticket_price'],
            booking['currency'],
            booking['booking_time'],
            booking['status']
        ])
    
    output.seek(0)
    csv_data = output.getvalue()
    
    from flask import Response
    return Response(
        csv_data,
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=ticket_bookings.csv'}
    )

@app.route('/create-event')
def create_event():
    """Event creation page"""
    return render_template('create-event.html')

# Sample data initialization for analytics
analytics_data = {
    'revenue': {
        'total': 7852000,
        'change': 8.1,
        'weekly_data': [
            {'day': 'Mon', 'sales': 45, 'revenue': 2300000},
            {'day': 'Tue', 'sales': 32, 'revenue': 1800000},
            {'day': 'Wed', 'sales': 68, 'revenue': 3200000},
            {'day': 'Thu', 'sales': 55, 'revenue': 2900000},
            {'day': 'Fri', 'sales': 89, 'revenue': 4100000},
            {'day': 'Sat', 'sales': 120, 'revenue': 5800000},
            {'day': 'Sun', 'sales': 95, 'revenue': 4500000}
        ]
    },
    'engagement': {
        'live_attendance': 240,
        'active_polls': 3,
        'qa_questions': 47,
        'breakdown': [
            {'name': 'Poll Participation', 'value': 40},
            {'name': 'Q&A Sessions', 'value': 32},
            {'name': 'Survey Responses', 'value': 28}
        ]
    }
}

feedback_data = {
    'total_responses': 2568,
    'avg_rating': 4.6,
    'response_rate': 89,
    'nps': 67,
    'ratings': [
        {'category': 'Overall Satisfaction', 'rating': 85},
        {'category': 'Content Quality', 'rating': 92},
        {'category': 'Organization', 'rating': 78},
        {'category': 'Venue Quality', 'rating': 88}
    ],
    'sentiment': {'positive': 68, 'neutral': 22, 'negative': 10},
    'comments': [
        {
            'rating': 5,
            'comment': 'Excellent conference! Very informative.',
            'attendee': 'Sarah Johnson',
            'session': 'Tech Panel Discussion'
        }
    ]
}

@app.route('/api/dashboard', methods=['GET'])
def get_dashboard_stats():
    """Get dashboard overview statistics"""
    total_events = len(events)
    total_revenue = sum(event.get('ticketPrice', 0) * event.get('attendees', 0) for event in events)
    total_attendees = sum(event.get('attendees', 0) for event in events)
    avg_rating = feedback_data.get('avg_rating', 4.6)
    
    return jsonify({
        'stats': {
            'total_events': total_events,
            'total_revenue': total_revenue,
            'total_attendees': total_attendees,
            'avg_rating': avg_rating
        },
        'recent_events': events[-4:],  # Last 4 events
        'revenue_trend': analytics_data['revenue']['weekly_data']
    })

@app.route('/api/events', methods=['GET'])
def get_events():
    """Get all events"""
    return jsonify({'events': events})

@app.route('/api/analytics/revenue', methods=['GET'])
def get_revenue_analytics():
    """Get revenue and ticket sales analytics"""
    return jsonify(analytics_data['revenue'])

@app.route('/api/analytics/engagement', methods=['GET'])
def get_engagement_analytics():
    """Get engagement metrics"""
    return jsonify(analytics_data['engagement'])

@app.route('/api/feedback', methods=['GET'])
def get_feedback_analytics():
    """Get post-event feedback analytics"""
    return jsonify(feedback_data)

@app.route('/api/polls', methods=['GET', 'POST', 'DELETE'])
def handle_polls():
    """Manage polls for events"""
    if request.method == 'GET':
        # Return sample polls data
        polls = [
            {'id': 1, 'question': "What's your favorite session topic?", 'responses': 145, 'active': True},
            {'id': 2, 'question': "Rate the venue quality", 'responses': 89, 'active': False}
        ]
        return jsonify({'polls': polls})
    
    elif request.method == 'POST':
        data = request.get_json()
        new_poll = {
            'id': len(polls) + 1 if 'polls' in locals() else 1,
            'question': data.get('question'),
            'responses': 0,
            'active': True
        }
        return jsonify({'message': 'Poll created successfully', 'poll': new_poll}), 201

@app.route('/api/export/<data_type>', methods=['GET'])
def export_data(data_type):
    """Export various data types as CSV/Excel"""
    if data_type == 'revenue':
        # In a real application, generate CSV/Excel file
        return jsonify({'message': f'Revenue data exported successfully', 'download_url': '/downloads/revenue.csv'})
    
    elif data_type == 'feedback':
        return jsonify({'message': f'Feedback data exported successfully', 'download_url': '/downloads/feedback.csv'})
    
    elif data_type == 'engagement':
        return jsonify({'message': f'Engagement data exported successfully', 'download_url': '/downloads/engagement.csv'})
    
    return jsonify({'error': 'Invalid data type'}), 400

@app.route('/api/live-updates', methods=['GET'])
def get_live_updates():
    """Get real-time updates for live events"""
    live_data = {
        'attendance': analytics_data['engagement']['live_attendance'],
        'new_polls': analytics_data['engagement']['active_polls'],
        'qa_questions': analytics_data['engagement']['qa_questions'],
        'timestamp': datetime.now().isoformat()
    }
    return jsonify(live_data)

@app.route('/api/events/<int:event_id>/analytics', methods=['GET'])
def get_event_analytics(event_id):
    """Get analytics for specific event"""
    event = next((e for e in events if e['id'] == event_id), None)
    if not event:
        return jsonify({'error': 'Event not found'}), 404
    
    # Generate mock analytics for the event
    event_analytics = {
        'event': event,
        'revenue': event['ticketPrice'] * event['attendees'],
        'engagement_rate': 75,
        'satisfaction_score': 4.5,
        'attendance_trend': [
            {'time': '10:00', 'attendees': 50},
            {'time': '11:00', 'attendees': 120},
            {'time': '12:00', 'attendees': event['attendees']},
        ]
    }
    return jsonify(event_analytics)

if __name__ == '__main__':
    print("Starting Event Analytics Dashboard API...")
    print("API will be available at: http://localhost:5000")
    print("Available endpoints:")
    print("  - GET  /                           - API info")
    print("  - GET  /api/dashboard             - Dashboard stats")
    print("  - GET  /api/events                - Get events")
    print("  - POST /api/events                - Create event")
    print("  - GET  /api/analytics/revenue     - Revenue data")
    print("  - GET  /api/analytics/engagement  - Engagement data")
    print("  - GET  /api/feedback              - Feedback data")
    print("  - GET  /api/polls                 - Polls data")
    print("\nPress Ctrl+C to stop the server")
    app.run(debug=True, port=5000, host='0.0.0.0')