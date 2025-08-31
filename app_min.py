from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import os
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret')
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

system_status = {
	'status': 'active',
	'cameras_connected': 0,
	'alerts_active': 0,
	'last_update': datetime.now().isoformat()
}

@app.route('/api/health')
def health():
	return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

@app.route('/api/status')
def status():
	return jsonify(system_status)

@app.route('/api/process-frame', methods=['POST'])
def process_frame():
	data = request.get_json() or {}
	detection = {
		'detections': [{'class': 'person', 'confidence': 0.95, 'bbox': [100, 100, 200, 300], 'threat_level': 'normal'}],
		'processing_time': 80.0,
		'camera_id': data.get('camera_id', 'unknown'),
		'timestamp': datetime.now().isoformat()
	}
	socketio.emit('detection', detection)
	return jsonify(detection)

@socketio.on('connect')
def on_connect():
	emit('status', system_status)

if __name__ == '__main__':
	socketio.run(app, host=os.getenv('HOST','0.0.0.0'), port=int(os.getenv('PORT',5000)), debug=False)

