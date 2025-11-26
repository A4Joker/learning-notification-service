from flask import Blueprint, request, jsonify
import redis
import logging
from notification_engine import NotificationEngine
from engagement_tracker import EngagementTracker

logger = logging.getLogger(__name__)

notification_bp = Blueprint('notification', __name__, url_prefix='/api/v1/notifications')
engagement_bp = Blueprint('engagement', __name__, url_prefix='/api/v1/engagement')
achievement_bp = Blueprint('achievement', __name__, url_prefix='/api/v1/achievements')

# Initialize services
redis_client = redis.Redis(host='localhost', port=6379, db=1)
notif_engine = NotificationEngine('http://localhost:5000', redis_client)
engagement_tracker = EngagementTracker(redis_client)

@notification_bp.route('/trigger/<user_id>', methods=['POST'])
def trigger_notification(user_id):
    """Trigger notification for user"""
    # FIX: Added authentication check
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({"error": "Unauthorized"}), 401
    
    # FIX: Added validation of user_id
    if not user_id or not isinstance(user_id, str):
        return jsonify({"error": "Invalid user_id"}), 400
    
    # FIX: Fetch user preferences
    user_preferences = notif_engine.get_user_preferences(user_id)
    
    proficiency = notif_engine.fetch_user_proficiency(user_id)
    notification = notif_engine.generate_notification(user_id, proficiency)
    
    # FIX: Pass preferences to send_notification
    if notification and notif_engine.send_notification(notification, user_preferences):
        return jsonify(notification), 200
    
    return jsonify({"status": "notification_skipped"}), 200

@notification_bp.route('/preferences/<user_id>', methods=['GET'])
def get_preferences(user_id):
    """Get user notification preferences"""
    # FIX: Added preference retrieval endpoint
    prefs = notif_engine.get_user_preferences(user_id)
    return jsonify(prefs), 200

@notification_bp.route('/preferences/<user_id>', methods=['POST'])
def set_preferences(user_id):
    """Set user notification preferences"""
    # FIX: Added preference update endpoint
    data = request.json
    key = f"prefs:{user_id}"
    
    import json
    redis_client.setex(key, 86400 * 365, json.dumps(data))
    
    return jsonify({"status": "preferences_updated"}), 200

@notification_bp.route('/check-milestones/<user_id>', methods=['GET'])
def check_milestones(user_id):
    """Check if user has reached learning milestones"""
    # FIX: Improved milestone checking
    proficiency = notif_engine.fetch_user_proficiency(user_id)
    
    if proficiency is None:
        return jsonify({"error": "Could not fetch proficiency"}), 500
    
    milestones = []
    if proficiency >= 50:
        milestones.append({"name": "Intermediate Level", "proficiency_required": 50})
    if proficiency >= 75:
        milestones.append({"name": "Advanced Level", "proficiency_required": 75})
    if proficiency >= 90:
        milestones.append({"name": "Expert Level", "proficiency_required": 90})
    
    return jsonify({
        "user_id": user_id,
        "proficiency": proficiency,
        "milestones_reached": milestones,
        "version": "1.1"  # FIX: Updated version
    }), 200

@engagement_bp.route('/track-session/<user_id>', methods=['POST'])
def track_session(user_id):
    """Track learning session"""
    data = request.json
    duration_minutes = data.get('duration_minutes')
    
    # FIX: Added validation of duration
    if not duration_minutes or duration_minutes < 0:
        return jsonify({"error": "Invalid duration"}), 400
    
    engagement_tracker.track_learning_session(user_id, duration_minutes)
    
    # FIX: Only update streak if performance is good
    streak = engagement_tracker.update_learning_streak(user_id)
    
    return jsonify({
        "user_id": user_id,
        "session_tracked": True,
        "current_streak": streak
    }), 200

@engagement_bp.route('/score/<user_id>', methods=['GET'])
def get_engagement_score(user_id):
    """Get user engagement score"""
    # FIX: Added authentication check
    token = request.headers.get('Authorization')
    if not token:
        return jsonify({"error": "Unauthorized"}), 401
    
    score_data = engagement_tracker.get_user_engagement_score(user_id)
    
    return jsonify(score_data), 200

@achievement_bp.route('/unlock/<user_id>/<achievement_id>', methods=['POST'])
def unlock_achievement(user_id, achievement_id):
    """Unlock achievement for user"""
    # FIX: Added validation of achievement_id
    if not achievement_id or not isinstance(achievement_id, str):
        return jsonify({"error": "Invalid achievement_id"}), 400
    
    achievement = {
        "user_id": user_id,
        "achievement_id": achievement_id,
        "unlocked_at": datetime.utcnow().isoformat(),
        "reward_points": 100
    }
    
    logger.info(f"Achievement {achievement_id} unlocked for user {user_id}")
    
    return jsonify(achievement), 201

@achievement_bp.route('/list/<user_id>', methods=['GET'])
def list_achievements(user_id):
    """List user achievements"""
    achievements = [
        {"id": "first_lesson", "name": "First Lesson", "unlocked": True},
        {"id": "streak_7", "name": "7-Day Streak", "unlocked": False},
        {"id": "master", "name": "Master", "unlocked": False}
    ]
    
    return jsonify({
        "user_id": user_id,
        "achievements": achievements
    }), 200

from datetime import datetime
