#!/usr/bin/env python3
"""
Notification System for SurveilAI
Handles SMS, Email, and Dashboard alerts
"""

import os
import logging
import smtplib
import requests
from datetime import datetime
from typing import List, Dict, Any, Optional
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class NotificationSystem:
    """Main notification system class"""
    
    def __init__(self, config: Dict[str, Any] = None):
        """Initialize notification system"""
        self.config = config or {
            'sms_enabled': True,
            'email_enabled': True,
            'dashboard_enabled': True,
            'emergency_contacts': [],
            'notification_channels': ['sms', 'email', 'dashboard']
        }
        
        # Initialize notification services
        self.twilio_client = None
        self.email_config = None
        
        # Load configuration
        self._load_config()
        
        logger.info("Notification system initialized")
    
    def _load_config(self):
        """Load notification configuration"""
        # Twilio configuration for SMS
        self.twilio_config = {
            'account_sid': os.getenv('TWILIO_ACCOUNT_SID'),
            'auth_token': os.getenv('TWILIO_AUTH_TOKEN'),
            'from_number': os.getenv('TWILIO_FROM_NUMBER')
        }
        
        # Email configuration
        self.email_config = {
            'smtp_server': os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
            'smtp_port': int(os.getenv('SMTP_PORT', '587')),
            'username': os.getenv('EMAIL_USERNAME'),
            'password': os.getenv('EMAIL_PASSWORD'),
            'from_email': os.getenv('FROM_EMAIL')
        }
        
        # Initialize Twilio client if credentials are available
        if all(self.twilio_config.values()):
            try:
                from twilio.rest import Client
                self.twilio_client = Client(
                    self.twilio_config['account_sid'],
                    self.twilio_config['auth_token']
                )
                logger.info("Twilio client initialized")
            except ImportError:
                logger.warning("Twilio library not installed")
            except Exception as e:
                logger.error(f"Failed to initialize Twilio: {e}")
    
    def send_alert(self, alert_data: Dict[str, Any], channels: List[str] = None) -> Dict[str, Any]:
        """
        Send alert through specified channels
        
        Args:
            alert_data: Alert information
            channels: List of channels to use (sms, email, dashboard)
            
        Returns:
            Dictionary with notification results
        """
        if channels is None:
            channels = self.config['notification_channels']
        
        results = {
            'alert_id': alert_data.get('id'),
            'timestamp': datetime.now().isoformat(),
            'channels': {},
            'success': True
        }
        
        try:
            # Send SMS
            if 'sms' in channels and self.config['sms_enabled']:
                sms_result = self._send_sms(alert_data)
                results['channels']['sms'] = sms_result
                if not sms_result['success']:
                    results['success'] = False
            
            # Send Email
            if 'email' in channels and self.config['email_enabled']:
                email_result = self._send_email(alert_data)
                results['channels']['email'] = email_result
                if not email_result['success']:
                    results['success'] = False
            
            # Dashboard notification
            if 'dashboard' in channels and self.config['dashboard_enabled']:
                dashboard_result = self._send_dashboard_notification(alert_data)
                results['channels']['dashboard'] = dashboard_result
                if not dashboard_result['success']:
                    results['success'] = False
            
            logger.info(f"Alert sent through channels: {list(results['channels'].keys())}")
            
        except Exception as e:
            logger.error(f"Error sending alert: {e}")
            results['success'] = False
            results['error'] = str(e)
        
        return results
    
    def _send_sms(self, alert_data: Dict[str, Any]) -> Dict[str, Any]:
        """Send SMS alert"""
        result = {'success': False, 'message': ''}
        
        try:
            if not self.twilio_client:
                result['message'] = 'Twilio client not available'
                return result
            
            # Get emergency contacts
            contacts = self._get_emergency_contacts()
            if not contacts:
                result['message'] = 'No emergency contacts configured'
                return result
            
            # Prepare SMS message
            message = self._format_sms_message(alert_data)
            
            # Send to all emergency contacts
            sent_count = 0
            for contact in contacts:
                if contact.get('phone'):
                    try:
                        sms = self.twilio_client.messages.create(
                            body=message,
                            from_=self.twilio_config['from_number'],
                            to=contact['phone']
                        )
                        sent_count += 1
                        logger.info(f"SMS sent to {contact['phone']}: {sms.sid}")
                    except Exception as e:
                        logger.error(f"Failed to send SMS to {contact['phone']}: {e}")
            
            result['success'] = sent_count > 0
            result['message'] = f"SMS sent to {sent_count} contacts"
            
        except Exception as e:
            result['message'] = f"SMS sending failed: {str(e)}"
            logger.error(f"SMS error: {e}")
        
        return result
    
    def _send_email(self, alert_data: Dict[str, Any]) -> Dict[str, Any]:
        """Send email alert"""
        result = {'success': False, 'message': ''}
        
        try:
            if not all(self.email_config.values()):
                result['message'] = 'Email configuration incomplete'
                return result
            
            # Get emergency contacts
            contacts = self._get_emergency_contacts()
            if not contacts:
                result['message'] = 'No emergency contacts configured'
                return result
            
            # Prepare email
            subject, body = self._format_email_message(alert_data)
            
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.email_config['from_email']
            msg['Subject'] = subject
            
            # Add recipients
            recipients = [contact['email'] for contact in contacts if contact.get('email')]
            if not recipients:
                result['message'] = 'No email recipients configured'
                return result
            
            msg['To'] = ', '.join(recipients)
            msg.attach(MIMEText(body, 'html'))
            
            # Send email
            with smtplib.SMTP(self.email_config['smtp_server'], self.email_config['smtp_port']) as server:
                server.starttls()
                server.login(self.email_config['username'], self.email_config['password'])
                server.send_message(msg)
            
            result['success'] = True
            result['message'] = f"Email sent to {len(recipients)} recipients"
            logger.info(f"Email alert sent to {len(recipients)} recipients")
            
        except Exception as e:
            result['message'] = f"Email sending failed: {str(e)}"
            logger.error(f"Email error: {e}")
        
        return result
    
    def _send_dashboard_notification(self, alert_data: Dict[str, Any]) -> Dict[str, Any]:
        """Send dashboard notification (WebSocket)"""
        result = {'success': False, 'message': ''}
        
        try:
            # This would typically emit a WebSocket event
            # For now, we'll just log it
            notification = {
                'type': 'alert',
                'data': alert_data,
                'timestamp': datetime.now().isoformat()
            }
            
            # In a real implementation, you would emit this via SocketIO
            # socketio.emit('alert', notification)
            
            logger.info(f"Dashboard notification: {notification}")
            result['success'] = True
            result['message'] = 'Dashboard notification sent'
            
        except Exception as e:
            result['message'] = f"Dashboard notification failed: {str(e)}"
            logger.error(f"Dashboard notification error: {e}")
        
        return result
    
    def _format_sms_message(self, alert_data: Dict[str, Any]) -> str:
        """Format alert data for SMS"""
        severity = alert_data.get('severity', 'unknown').upper()
        alert_type = alert_data.get('type', 'threat_detected').replace('_', ' ').title()
        location = alert_data.get('location', 'Unknown location')
        timestamp = datetime.now().strftime('%H:%M:%S')
        
        message = f"🚨 {severity} ALERT: {alert_type}\n"
        message += f"📍 Location: {location}\n"
        message += f"⏰ Time: {timestamp}\n"
        message += f"📋 ID: {alert_data.get('id', 'N/A')}"
        
        return message
    
    def _format_email_message(self, alert_data: Dict[str, Any]) -> tuple:
        """Format alert data for email"""
        severity = alert_data.get('severity', 'unknown').upper()
        alert_type = alert_data.get('type', 'threat_detected').replace('_', ' ').title()
        location = alert_data.get('location', 'Unknown location')
        description = alert_data.get('description', 'No description available')
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        subject = f"🚨 {severity} ALERT: {alert_type} - {location}"
        
        # HTML body
        body = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .alert {{ border: 2px solid #ff4444; padding: 20px; border-radius: 5px; }}
                .severity-high {{ background-color: #ffebee; }}
                .severity-critical {{ background-color: #ffcdd2; }}
                .header {{ color: #d32f2f; font-size: 24px; font-weight: bold; }}
                .details {{ margin-top: 15px; }}
                .detail-row {{ margin: 5px 0; }}
                .label {{ font-weight: bold; color: #333; }}
            </style>
        </head>
        <body>
            <div class="alert severity-{alert_data.get('severity', 'high')}">
                <div class="header">🚨 {severity} ALERT</div>
                <div class="details">
                    <div class="detail-row">
                        <span class="label">Type:</span> {alert_type}
                    </div>
                    <div class="detail-row">
                        <span class="label">Location:</span> {location}
                    </div>
                    <div class="detail-row">
                        <span class="label">Time:</span> {timestamp}
                    </div>
                    <div class="detail-row">
                        <span class="label">Alert ID:</span> {alert_data.get('id', 'N/A')}
                    </div>
                    <div class="detail-row">
                        <span class="label">Description:</span> {description}
                    </div>
                </div>
            </div>
            <p style="margin-top: 20px; color: #666;">
                This is an automated alert from the SurveilAI system. 
                Please take appropriate action immediately.
            </p>
        </body>
        </html>
        """
        
        return subject, body
    
    def _get_emergency_contacts(self) -> List[Dict[str, str]]:
        """Get emergency contacts from configuration"""
        contacts = self.config.get('emergency_contacts', [])
        
        # If no contacts in config, try environment variables
        if not contacts:
            security_phone = os.getenv('SECURITY_PHONE')
            security_email = os.getenv('SECURITY_EMAIL')
            
            if security_phone or security_email:
                contacts.append({
                    'name': 'Security Team',
                    'phone': security_phone,
                    'email': security_email
                })
        
        return contacts
    
    def update_config(self, new_config: Dict[str, Any]):
        """Update notification configuration"""
        self.config.update(new_config)
        logger.info("Notification configuration updated")
    
    def test_notifications(self) -> Dict[str, Any]:
        """Test all notification channels"""
        test_alert = {
            'id': 'test_alert_001',
            'type': 'test_notification',
            'severity': 'medium',
            'location': 'Test Location',
            'description': 'This is a test notification from SurveilAI system',
            'timestamp': datetime.now().isoformat()
        }
        
        logger.info("Testing notification channels...")
        return self.send_alert(test_alert)


class AlertManager:
    """Manages alert lifecycle and escalation"""
    
    def __init__(self, notification_system: NotificationSystem):
        """Initialize alert manager"""
        self.notification_system = notification_system
        self.active_alerts = {}
        self.alert_history = []
        
    def create_alert(self, detection_result: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create alert from detection result"""
        threat_analysis = detection_result.get('threat_analysis', {})
        overall_threat = threat_analysis.get('overall_threat', 'normal')
        
        # Only create alerts for medium+ threat levels
        if overall_threat in ['medium', 'high', 'critical']:
            alert_id = f"alert_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            alert = {
                'id': alert_id,
                'type': 'threat_detected',
                'severity': overall_threat,
                'camera_id': detection_result.get('camera_id'),
                'location': self._get_location_from_camera(detection_result.get('camera_id')),
                'timestamp': detection_result['timestamp'],
                'status': 'active',
                'description': f"Threat detected with score: {threat_analysis.get('threat_score', 0):.2f}",
                'detections': detection_result.get('detections', []),
                'threat_analysis': threat_analysis
            }
            
            # Store alert
            self.active_alerts[alert_id] = alert
            self.alert_history.append(alert)
            
            # Send notifications
            notification_result = self.notification_system.send_alert(alert)
            alert['notification_result'] = notification_result
            
            logger.info(f"Alert created: {alert_id} - {overall_threat}")
            return alert
        
        return None
    
    def resolve_alert(self, alert_id: str, resolution_notes: str = None) -> bool:
        """Mark alert as resolved"""
        if alert_id in self.active_alerts:
            alert = self.active_alerts[alert_id]
            alert['status'] = 'resolved'
            alert['resolved_at'] = datetime.now().isoformat()
            alert['resolution_notes'] = resolution_notes
            
            del self.active_alerts[alert_id]
            
            logger.info(f"Alert resolved: {alert_id}")
            return True
        
        return False
    
    def get_active_alerts(self) -> List[Dict[str, Any]]:
        """Get all active alerts"""
        return list(self.active_alerts.values())
    
    def get_alert_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get alert history"""
        return self.alert_history[-limit:]
    
    def _get_location_from_camera(self, camera_id: str) -> str:
        """Get location name from camera ID"""
        # In a real implementation, this would query a database
        camera_locations = {
            'cam_001': 'Building A, Floor 1',
            'cam_002': 'Building A, Ground Floor',
            'cam_003': 'Parking Lot A',
            'cam_004': 'Main Entrance'
        }
        return camera_locations.get(camera_id, 'Unknown location')


# Example usage
if __name__ == "__main__":
    # Initialize notification system
    notification_system = NotificationSystem()
    
    # Test notifications
    test_result = notification_system.test_notifications()
    print("Test Results:")
    print(test_result)
    
    # Initialize alert manager
    alert_manager = AlertManager(notification_system)
    
    # Create test detection result
    test_detection = {
        'camera_id': 'cam_001',
        'timestamp': datetime.now().isoformat(),
        'threat_analysis': {
            'overall_threat': 'high',
            'threat_score': 0.75,
            'high_priority_detections': [
                {'class': 'fire', 'confidence': 0.85, 'threat_level': 'high'}
            ]
        },
        'detections': [
            {'class': 'fire', 'confidence': 0.85, 'threat_level': 'high'}
        ]
    }
    
    # Create alert
    alert = alert_manager.create_alert(test_detection)
    if alert:
        print(f"\nAlert created: {alert['id']}")
        print(f"Status: {alert['status']}")
        print(f"Severity: {alert['severity']}")


