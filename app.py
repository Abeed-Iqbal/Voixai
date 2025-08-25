from flask import Flask, request, jsonify
from flask_cors import CORS
import datetime
import random
#create flask app 
app = Flask(__name__)
CORS(app)
#allow all web requests
#simple in memory storage (use data base in production)
users = {}
messages = {}
calls = {}
events = {}
def get_time():
    return datetime.datetime.now().strftime("%Y-%m-%D %H:%M:%S")
def create_id(prefix=""):
    import time
    return f"{prefix}_{int(time.time())}_{random.randint(1000,9999)}"
@app.route('/', methods=['GET'])
def home():
    return jsonify({
        'message': 'Voix AI backend is running!',
        'status': 'working',
        'time': get_time()
    })
@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'healthy',
        'users': len(users),
        'messages': len(calls),
        'time': get_time() 
    })
@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data received'}), 400
        user_id = create_id('user')
        user = {
            'id': user_id,
            'name': data.get('name', 'User'),
            'email': data.get('email', ''),
            'phone':data.get('phone', ''),
            'login_time': get_time()
        }
        users[user_id] = user
        return jsonify({
            'success': True,
            'user': user,
            'message': 'login successful!'
        })
    except Exception as e:
     return jsonify({'error': f'login failed: {str(e)}'}), 500
@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({'error': 'No message provided'}), 400
        user_message = data['message']
        user_id = data.get('user_id', 'anonymous')
        ai_response = get_ai_response(user_message)
        suggestion = get_suggestions(user_message)
        conversation_id = create_id('msg')
        conversation = {
            'id': conversation_id,
            'user_id': user_id,
            'user_message': user_message,
            'ai_response': ai_response,
            'time': get_time()
        }
        if user_id not in messages:
            messages[user_id] = []
            messages[user_id].append(conversation)
            return jsonify({
                'success': True,
                'response': ai_response,
                'suggestions': suggestion
            })
    except Exception as e:
        return jsonify({'error': f'Chat failed: {str(e)}'}), 500
def get_ai_response(message):
    message = message.lower()
    if 'hello' in message or 'hi' in message:
        return "Hello! Iam your AI assistant. How can I help you today?"
    elif 'call' in message:
        return "I can help you make calls! would tou like to call someone or see your call history?"
    elif 'schedule' in message or 'meeting' in message:
        return "I can help you schedule events. what would you like to schedule and when?"
    elif 'help' in message:
        return "I can help you with calls, messages, schedulling events and viewing your activity. What do you need?"
    elif 'thank' in message:
        return "You re welcome! Anything else T can help you with?"
    else:
        responses = [
            "That is interesting! How can I help you with that?"
            "I understand. What would you like me to do?"
            "Iam here to help! What do you need assistance with?"
            "Got it! How can I assist you further?"
        ]
        return random.choice(responses)
def get_suggestions(message):
    message = message.lower()
    if'call' in message:
        return ['Make a call', 'View call history', 'Add Contacy', 'call setting']
    elif 'schedule' in message:
        return ['Schedule now', 'View calendar', 'Set reminder', 'Cancel event']
    elif 'help' in message:
        return ['Show features', 'How to call', 'How to schedule', 'Contact support']
    else:
        return ['That helps!', 'Tell me more', 'what elae?', 'Thank you']
@app.route('/api/call', methods=['POST'])
def make_call():
    try:
        data = request.get_json()
        if not data or 'phone_number' not in data:
            return jsonify({'error': 'Phone number required'}), 400
        phone_number = data['phone_number']
        user_id = data.get('user_id', 'anonymous')
        call_id = create_id('call')
        call = {
            'id': call_id,
            'user_id': user_id,
            'phone_number': phone_number,
            'status': 'calling',
            'start_time': get_time(),
            'duration': 0
        }
        calls[call_id] = call
        return jsonify({
            'success': True,
            'call_id': call_id,
            'status': 'calling',
            'message': f'calling {phone_number}...'
        })
    except Exception as e:
        return jsonify({'error': f'call failed: {str(e)}'}), 500
@app.route('/api/call/end', methods=['POST'])    
def end_call():
    try:
        data = request.get_json()
        if not data or 'call_id' not in data:
            return jsonify({'error': 'Call ID required'}), 400
        call_id = data['call_id']
        if call_id not in calls:
            return jsonify({'error': 'Call not found'}), 404
        calls[call_id]['status'] = 'ended'
        calls[call_id]['end_time'] = get_time()
        calls[call_id]['duration'] = random.randint(30, 600)
        return jsonify({
            'success': True,
            'call_id': call_id,
            'status': 'ended',
            'duration': calls[call_id]['duration']
        })
    except Exception as e:
        return jsonify({'error': f'End call failed: {str(e)}'}), 500
@app.route('/api/calls', methods=['GET'])    
def get_calls():
    try:
        user_id = request.args.get('user_id', 'anonymous')
        user_calls =[]
        for call in calls.values():
            if call['user_id'] == user_id:
                user_calls.append(call)
        user_calls.sort(key=lambda x: x['start_time'], reverse=True)
        return jsonify({
            'success': True,
            'calls': user_calls,
            'total': len(user_calls)
        })
    except Exception as e:
        return jsonify({'error': f'Get calls failed: {str(e)}'}), 500
@app.route('/api/event', methods=['GET'])    
def create_event():
    try:
        data = request.get_json()
        if not data or 'title' not in data:
            return jsonify({'error': 'Event title required'}), 400
        user_id = data.get('user_id', 'anonymous')
        event_id = create_id('event')
        event = {
            'id': event_id,
            'user_id': user_id,
            'title': data['title'],
            'description': data.get('description', ''),
            'start_time': data.get('start_time', ''),
            'end_time': data.get('end_time', ''),
            'location': data.get('location', ''),
            'created_time': get_time()
        }
        events[event_id] = event
        return jsonify({
            'success': True,
            'event': event,
            'message': 'Event created successfully!'
        })
    except Exception as e:
        return jsonify({'error': f'Created event failed: {str(e)}'}), 500
@app.route('/api/events', methods=['GET'])    
def get_events():
    try:
        user_id = request.args.get('user_id', 'anonymous')
        user_events = []
        for event in event.values():
            if event['user_id'] == user_id:
                user_events.append(event)
        user_events.sort(key=lambda x: x['created_time'], reverse=True)
        return jsonify({
            'success': True,
            'events': user_events,
            'total': len(user_events)
        })
    except Exception as e:
        return jsonify({'error': f'Get events failed: {str(e)}'}), 500
@app.route('/api/stats', methods=['GET'])    
def get_stats():
    try:
        user_id = request.args.get('user_id', 'anonymous')
        user_messages = len(messages.get(user_id, []))
        user_calls = len([call for call in calls.values() if call['user_id'] == user_id])
        user_events = len([event for event in events.values() if event['user_id'] == user_id])
        user_call_list = [call for call in calls.values() if call['user_id'] == user_id and call.get('duration', 0) > 0]
        avg_duration = sum(call['duration'] for call in user_call_list) / len(user_call_list) if user_call_list else 0
        stats = {
            'messages': user_messages,
            'calls': user_calls,
            'events':user_events,
            'avg_call_duration': round(avg_duration, 1),
            'ai_efficiency': 95,
            'updated':get_time()
        }
        return jsonify({
            'success':True,
            'stats': stats
        })
    except Exception as e:
        return jsonify({'error': f'Get stats failed: {str(e)}'}), 500
@app.route('/api/admin', methods=['GET'])    
def admin_info():
    try:
        info = {
            'total_users': len(users),
            'total_messages': sum(len(msgs) for msgs in messages.values()),
            'total_calls': len(calls),
            'total_events': len(events),
            'server_time': get_time(),
            'status': 'running'
        }
        return jsonify({
            'success':True,
            'info': info
        })
    except Exception as e:
        return jsonify({'error': f'Admin info failed: {str(e)}'}), 500
def add_test_data():
    test_user_id = 'test_user_123'
    users[test_user_id] = {
        'id': test_user_id,
        'name': 'Test User',
        'email': 'test@voixai.com',
        'phone': '+1234567890',
        'login_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    messages[test_user_id] = [{
            'id': 'test_msg_1',
            'user_id': test_user_id,
            'user_message': 'Hello',
            'ai_response': 'Hello! How can I help you?',
            'time': get_time()  
    }]
    calls['test_call_1'] = {
            'id': 'test_call_1',
            'user_id': test_user_id,
            'phone_number': '+0987654321',
            'status': 'ended',
            'start_time': get_time(),
            'duration': 120   
    }
    events['test_event_1'] = {
            'id': 'test_event_1',
            'user_id': test_user_id,
            'title': 'Team Meeting',
            'description': 'Weekly team meeting',
            'start_time': '2024-01-15 14:00:00',
            'created_time': get_time()   
    }
print("Test data added successfully!")
if __name__ == '__main__':
    print("Starting Simple Voix AI Backened...")
    add_test_data()
    print("Server starting on http://localhost:5000")
    print("")
    print("Avaliable Endpoints:")
    print("GET/-Home page")
    print("GET/health-Health check")
    print("POST/api/login-User login")
    print("POST/chat-AI chat")
    print("POST/api/call-Make call")
    print("POST/api/call/end-End call")
    print("POST/api/calls-Get call history")
    print("POST/api/event-Create events")
    print("GET/api/events-Get events")
    print("GET/api/stats-Get user stats")
    print("GET/api/admin-Admin info")
    print("")
    print("Backend ready! you can now use your Voix AI app.")
    app.run(host='0.0.0.0', port=5000, debug=True)