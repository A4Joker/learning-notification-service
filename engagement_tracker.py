import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class EngagementTracker:
    """
    Tracks user engagement and learning streaks
    ISSUE: No persistence layer, all data lost on restart
    ISSUE: No synchronization with other services
    """
    
    def __init__(self, redis_client):
        self.redis = redis_client
        self.streak_key_prefix = "streak"
        self.engagement_key_prefix = "engagement"
    
    def track_learning_session(self, user_id, duration_minutes):
        """
        Track user learning session
        ISSUE: No validation of duration
        ISSUE: Doesn't sync with learning-api-service time tracking
        """
        key = f"{self.engagement_key_prefix}:{user_id}:{datetime.utcnow().date()}"
        
        # ISSUE: Overwrites previous session instead of accumulating
        self.redis.setex(key, 86400 * 7, duration_minutes)
        logger.info(f"Tracked {duration_minutes} min session for user {user_id}")
    
    def update_learning_streak(self, user_id):
        """
        Update user's learning streak
        ISSUE: No consideration for time gaps
        ISSUE: Doesn't check if user actually learned
        """
        key = f"{self.streak_key_prefix}:{user_id}"
        current_streak = self.redis.get(key)
        
        if current_streak:
            new_streak = int(current_streak) + 1
        else:
            new_streak = 1
        
        # ISSUE: Hardcoded 30 day TTL, should be configurable
        self.redis.setex(key, 86400 * 30, new_streak)
        
        logger.info(f"Updated streak for user {user_id}: {new_streak}")
        return new_streak
    
    def get_user_engagement_score(self, user_id):
        """
        Calculate user engagement score
        ISSUE: Arbitrary calculation without proper weighting
        ISSUE: Doesn't consider learning effectiveness
        """
        streak_key = f"{self.streak_key_prefix}:{user_id}"
        streak = int(self.redis.get(streak_key) or 0)
        
        # ISSUE: Simple linear calculation, doesn't reflect real engagement
        engagement_score = streak * 10
        
        # ISSUE: No upper limit, score can be unrealistic
        return {
            "user_id": user_id,
            "engagement_score": engagement_score,
            "streak": streak,
            "calculated_at": datetime.utcnow().isoformat()
        }
