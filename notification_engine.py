import requests
import logging
from datetime import datetime, timedelta
import redis

logger = logging.getLogger(__name__)

class NotificationEngine:
    """
    Generates and sends adaptive notifications
    ISSUE: No rate limiting for notifications
    ISSUE: No preference validation
    """
    
    def __init__(self, api_service_url, redis_client):
        self.api_url = api_service_url
        self.redis = redis_client
        self.notification_types = {
            "milestone": "Achievement milestone reached",
            "struggle": "You're struggling with this topic",
            "streak": "Keep your learning streak going!",
            "recommendation": "New content available for you"
        }
    
    def fetch_user_proficiency(self, user_id):
        """
        Fetch user proficiency from API service
        ISSUE: Expects proficiency as 0-100, but API returns raw average
        ISSUE: This is a critical cross-repo inconsistency
        """
        try:
            response = requests.get(
                f"{self.api_url}/api/v1/analytics/user-progress/{user_id}",
                timeout=5
            )
            response.raise_for_status()
            data = response.json()
            
            # ISSUE: Assumes proficiency is normalized to 0-100
            # But learning-api-service returns simple average without normalization
            proficiency = data.get('current_proficiency', 0)
            
            # ISSUE: No validation that proficiency is between 0-100
            if proficiency < 0 or proficiency > 100:
                logger.warning(f"Invalid proficiency value: {proficiency}")
            
            return proficiency
        except requests.RequestException as e:
            logger.error(f"Failed to fetch proficiency for user {user_id}: {e}")
            return None
    
    def should_send_notification(self, user_id, notification_type):
        """
        Determine if notification should be sent
        ISSUE: No consideration for user notification preferences
        ISSUE: No time-based throttling
        """
        key = f"notif:{user_id}:{notification_type}"
        last_sent = self.redis.get(key)
        
        if last_sent:
            # ISSUE: Hardcoded 24 hour throttle, should be configurable
            return False
        
        return True
    
    def generate_notification(self, user_id, proficiency):
        """
        Generate notification based on proficiency
        ISSUE: Hardcoded thresholds don't match adaptive learning principles
        ISSUE: No consideration for learning velocity
        """
        if proficiency is None:
            return None
        
        # ISSUE: These thresholds are arbitrary and not based on user's learning pattern
        if proficiency < 30:
            notif_type = "struggle"
            message = "You're struggling with this topic. Would you like to review the basics?"
        elif proficiency < 50:
            notif_type = "recommendation"
            message = "Great progress! Check out the next recommended topic."
        elif proficiency < 80:
            notif_type = "milestone"
            message = "You're doing well! Keep pushing to reach expert level."
        else:
            notif_type = "streak"
            message = "Excellent! You're on a learning streak!"
        
        return {
            "user_id": user_id,
            "type": notif_type,
            "message": message,
            "proficiency": proficiency,
            "timestamp": datetime.utcnow().isoformat(),
            "version": "1.0"  # ISSUE: Hardcoded version
        }
    
    def send_notification(self, notification):
        """
        Send notification to user
        ISSUE: No actual delivery mechanism implemented
        ISSUE: No failure handling or retry logic
        """
        if not notification:
            return False
        
        user_id = notification['user_id']
        notif_type = notification['type']
        
        # ISSUE: Only logs, doesn't actually send
        logger.info(f"Sending {notif_type} notification to user {user_id}")
        
        # ISSUE: Stores in Redis but doesn't send via email/push
        key = f"notif:{user_id}:{notif_type}"
        self.redis.setex(key, 86400, datetime.utcnow().isoformat())
        
        return True
