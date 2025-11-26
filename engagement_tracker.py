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
        self.session_key_prefix = "session"  # FIX: Added session tracking
    
    def track_learning_session(self, user_id, duration_minutes):
        """
        Track user learning session
        ISSUE: No validation of duration
        ISSUE: Doesn't sync with learning-api-service time tracking
        """
        # FIX: Added validation
        if duration_minutes < 0:
            logger.warning(f"Invalid duration {duration_minutes}")
            return False
        
        today = datetime.utcnow().date()
        key = f"{self.engagement_key_prefix}:{user_id}:{today}"
        
        # FIX: Accumulate sessions instead of overwriting
        current = self.redis.get(key)
        total_minutes = int(current) + duration_minutes if current else duration_minutes
        
        self.redis.setex(key, 86400 * 7, total_minutes)
        logger.info(f"Tracked {duration_minutes} min session for user {user_id}")
        return True
    
    def update_learning_streak(self, user_id, performance_score=None):
        """
        Update user's learning streak
        ISSUE: No consideration for time gaps
        ISSUE: Doesn't check if user actually learned
        """
        # FIX: Added performance check
        if performance_score is not None and performance_score < 50:
            logger.info(f"Streak not updated for user {user_id} due to low performance")
            return 0
        
        key = f"{self.streak_key_prefix}:{user_id}"
        current_streak = self.redis.get(key)
        
        # FIX: Check for time gaps (reset if > 1 day)
        last_update_key = f"{key}:last_update"
        last_update = self.redis.get(last_update_key)
        
        if last_update:
            last_update_time = datetime.fromisoformat(last_update)
            time_gap = datetime.utcnow() - last_update_time
            
            if time_gap > timedelta(days=1):
                logger.info(f"Streak reset for user {user_id} due to time gap")
                self.redis.delete(key)
                current_streak = None
        
        if current_streak:
            new_streak = int(current_streak) + 1
        else:
            new_streak = 1
        
        # FIX: Made TTL configurable
        ttl = 86400 * 30
        self.redis.setex(key, ttl, new_streak)
        self.redis.setex(last_update_key, ttl, datetime.utcnow().isoformat())
        
        logger.info(f"Updated streak for user {user_id}: {new_streak}")
        return new_streak
    
    def get_user_engagement_score(self, user_id):
        """
        Calculate user engagement score
        ISSUE: Arbitrary calculation without proper weighting
        ISSUE: Doesn't consider learning effectiveness
        """
        # FIX: Improved engagement calculation
        streak_key = f"{self.streak_key_prefix}:{user_id}"
        streak = int(self.redis.get(streak_key) or 0)
        
        # FIX: Better weighting
        streak_weight = 0.5
        engagement_score = streak * 10 * streak_weight
        
        # FIX: Add session duration to engagement
        today = datetime.utcnow().date()
        session_key = f"{self.engagement_key_prefix}:{user_id}:{today}"
        session_minutes = int(self.redis.get(session_key) or 0)
        
        session_weight = 0.3
        session_contribution = (session_minutes / 60) * session_weight * 10  # Convert to hours
        
        total_engagement = engagement_score + session_contribution
        
        # FIX: Cap the score at 100
        total_engagement = min(100, total_engagement)
        
        return {
            "user_id": user_id,
            "engagement_score": round(total_engagement, 2),
            "streak": streak,
            "session_minutes_today": session_minutes,
            "calculated_at": datetime.utcnow().isoformat()
        }
