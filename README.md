# Learning Notification Service - Adaptive Notifications

Service responsible for sending adaptive notifications to users based on their learning progress, proficiency levels, and engagement patterns.

## Features
- Personalized learning reminders
- Achievement notifications
- Difficulty milestone alerts
- Learning streak tracking
- Engagement-based notifications

## Dependencies
- Depends on: learning-api-service (for user proficiency data)
- Depends on: learning-mobile-app (for user contact info)
- Uses: Redis for task queuing
- Uses: Celery for async task processing
