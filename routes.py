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
    # ISSUE: No authentication check
    # ISSUE: No validation of user_id
    
    proficiency = notif_engine.fetch_user_proficiency(user_id)
    notification = notif_engine.generate_notification(user_id, proficiency)
    
    if notification and notif_engine.should_send_notification(user_id, notification['type']):
        success = notif_engine.send_notification(notification)
        return jsonify(notification), 200 if success else 500
    
    return jsonify({"status": "notification_skipped"}), 200

@notification_bp.route('/check-milestones/<user_id>', methods=['GET'])
def check_milestones(user_id):
    """Check if user has reached learning milestones"""
    # ISSUE: Doesn't fetch actual milestone definitions
    # ISSUE: Hardcoded milestone values
    
    proficiency = notif_engine.fetch_user_proficiency(user_id)
    
    if proficiency is None:
        return jsonify({"error": "Could not fetch proficiency"}), 500
    
    milestones = []
    if proficiency >= 50:
        milestones.append("Intermediate Level")
    if proficiency >= 75:
        milestones.append("Advanced Level")
    if proficiency >= 90:
        milestones.append("Expert Level")
    
    return jsonify({
        "user_id": user_id,
        "proficiency": proficiency,
        "milestones_reached": milestones,
        "version": "1.0"  # ISSUE: Hardcoded version
    }), 200

@engagement_bp.route('/track-session/<user_id>', methods=['POST'])
def track_session(user_id):
    """Track learning session"""
    data = request.json
    duration_minutes = data.get('duration_minutes')
    
    # ISSUE: No validation of duration
    engagement_tracker.track_learning_session(user_id, duration_minutes)
    
    # ISSUE: Doesn't update streak based on actual performance
    streak = engagement_tracker.update_learning_streak(user_id)
    
    return jsonify({
        "user_id": user_id,
        "session_tracked": True,
        "current_streak": streak
    }), 200

@engagement_bp.route('/score/<user_id>', methods=['GET'])
def get_engagement_score(user_id):
    """Get user engagement score"""
    # ISSUE: No authentication check
    score_data = engagement_tracker.get_user_engagement_score(user_id)
    
    return jsonify(score_data), 200

@achievement_bp.route('/unlock/<user_id>/<achievement_id>', methods=['POST'])
def unlock_achievement(user_id, achievement_id):
    """Unlock achievement for user"""
    # ISSUE: No validation of achievement_id
    # ISSUE: No check if user is eligible for achievement
    
    achievement = {
        "user_id": user_id,
        "achievement_id": achievement_id,
        "unlocked_at": datetime.utcnow().isoformat(),
        "reward_points": 100  # ISSUE: Hardcoded reward
    }
    
    logger.info(f"Achievement {achievement_id} unlocked for user {user_id}")
    
    return jsonify(achievement), 201

@achievement_bp.route('/list/<user_id>', methods=['GET'])
def list_achievements(user_id):
    """List user achievements"""
    # ISSUE: No actual achievement storage
    # ISSUE: Returns hardcoded achievements
    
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
