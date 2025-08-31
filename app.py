#!/usr/bin/env python3
"""
AI-Based Smart Surveillance & Emergency Response System
Main Flask Application
"""

import os
import logging
from datetime import datetime
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from flask_socketio import SocketIO, emit
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-here')
app.config['DEBUG'] = os.getenv('DEBUG', 'False').lower() == 'true'

# Initialize CORS and SocketIO
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Global variables for system state
system_status = {
    'status': 'active',
    'cameras_connected': 0,
    'alerts_active': 0,
    'last_update': datetime.now().isoformat()
}

# Mock data for demonstration
mock_cameras = [
    {
        'id': 'cam_001',
        'name': 'Main Entrance',
        'location': 'Building A, Floor 1',
        'status': 'active',
        'last_detection': None
    },
    {
        'id': 'cam_002',
        'name': 'Parking Lot',
        'location': 'Building A, Ground Floor',
        'status': 'active',
        'last_detection': None
    }
]

mock_alerts = []

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

@app.route('/api/status')
def get_system_status():
    """Get current system status"""
    return jsonify(system_status)

@app.route('/api/cameras')
def get_cameras():
    """Get list of all cameras"""
    return jsonify({
        'cameras': mock_cameras,
        'total': len(mock_cameras)
    })

@app.route('/api/cameras/<camera_id>')
def get_camera(camera_id):
    """Get specific camera details"""
    camera = next((cam for cam in mock_cameras if cam['id'] == camera_id), None)
    if camera:
        return jsonify(camera)
    return jsonify({'error': 'Camera not found'}), 404

@app.route('/api/alerts')
def get_alerts():
    """Get list of alerts"""
    limit = request.args.get('limit', 50, type=int)
    status = request.args.get('status', 'all')
    
    filtered_alerts = mock_alerts
    if status != 'all':
        filtered_alerts = [alert for alert in mock_alerts if alert['status'] == status]
    
    return jsonify({
        'alerts': filtered_alerts[:limit],
        'total': len(filtered_alerts)
    })

@app.route('/api/alerts/<alert_id>')
def get_alert(alert_id):
    """Get specific alert details"""
    alert = next((a for a in mock_alerts if a['id'] == alert_id), None)
    if alert:
        return jsonify(alert)
    return jsonify({'error': 'Alert not found'}), 404

@app.route('/api/process-frame', methods=['POST'])
def process_frame():
    """Process video frame for threat detection"""
    try:
        data = request.get_json()
        
        # Mock AI processing
        detection_result = {
            'detections': [
                {
                    'class': 'person',
                    'confidence': 0.95,
                    'bbox': [100, 100, 200, 300],
                    'threat_level': 'normal'
                }
            ],
            'processing_time': 85.2,
            'camera_id': data.get('camera_id', 'unknown'),
            'timestamp': datetime.now().isoformat()
        }
        
        # Emit real-time update via WebSocket
        socketio.emit('detection', detection_result)
        
        return jsonify(detection_result)
    
    except Exception as e:
        logger.error(f"Error processing frame: {str(e)}")
        return jsonify({'error': 'Failed to process frame'}), 500

@app.route('/api/config', methods=['GET', 'PUT'])
def manage_config():
    """Get or update system configuration"""
    if request.method == 'GET':
        return jsonify({
            'detection_sensitivity': 0.7,
            'alert_threshold': 0.8,
            'notification_channels': ['sms', 'email', 'dashboard'],
            'emergency_contacts': [
                {
                    'name': 'Security Team',
                    'phone': '+1234567890',
                    'email': 'security@company.com'
                }
            ]
        })
    
    elif request.method == 'PUT':
        try:
            config = request.get_json()
            # Here you would save the configuration to database
            logger.info(f"Configuration updated: {config}")
            return jsonify({'message': 'Configuration updated successfully'})
        except Exception as e:
            logger.error(f"Error updating configuration: {str(e)}")
            return jsonify({'error': 'Failed to update configuration'}), 500

# WebSocket event handlers
@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    logger.info(f"Client connected: {request.sid}")
    emit('status', system_status)

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    logger.info(f"Client disconnected: {request.sid}")

@socketio.on('request_status')
def handle_status_request():
    """Handle status request from client"""
    emit('status', system_status)

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    host = os.getenv('HOST', '0.0.0.0')
    
    logger.info(f"Starting SurveilAI system on {host}:{port}")
    socketio.run(app, host=host, port=port, debug=app.config['DEBUG'])


