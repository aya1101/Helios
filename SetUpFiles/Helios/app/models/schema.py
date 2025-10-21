import uuid
from sqlalchemy import (
    Table, Column, Integer, String, Text, Date, DateTime, Boolean, 
    ForeignKey, CheckConstraint, UniqueConstraint, Numeric
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(Text, unique=True, nullable=False)
    email = Column(Text, unique=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    date_of_birth = Column(Date)
    gender = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class HealthAssistantSession(Base):
    __tablename__ = "health_assistant_sessions"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    message = Column(Text)
    response = Column(Text)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

class Symptom(Base):
    __tablename__ = "symptoms"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(Text, unique=True, nullable=False)
    description = Column(Text)

class UserSymptomEntry(Base):
    __tablename__ = "user_symptom_entries"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    symptom_id = Column(Integer, ForeignKey("symptoms.id"))
    intensity = Column(Integer, CheckConstraint("intensity BETWEEN 1 AND 10"))
    reported_at = Column(DateTime(timezone=True), server_default=func.now())

class Minigame(Base):
    __tablename__ = "minigames"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(Text)
    description = Column(Text)
    difficulty_level = Column(Text)
    target_age_group = Column(Text)

class UserGameSession(Base):
    __tablename__ = "user_game_sessions"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    game_id = Column(Integer, ForeignKey("minigames.id"))
    score = Column(Integer)
    duration_seconds = Column(Integer)
    played_at = Column(DateTime(timezone=True), server_default=func.now())

class SleepLog(Base):
    __tablename__ = "sleep_logs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    sleep_start = Column(DateTime(timezone=True))
    sleep_end = Column(DateTime(timezone=True))
    sleep_quality = Column(Integer, CheckConstraint("sleep_quality BETWEEN 1 AND 10"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ExerciseLog(Base):
    __tablename__ = "exercise_logs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    exercise_type = Column(Text, nullable=False)
    duration_minutes = Column(Integer, CheckConstraint("duration_minutes > 0"))
    intensity_level = Column(Text, CheckConstraint("intensity_level IN ('low', 'moderate', 'high')"))
    calories_burned = Column(Integer)
    mood_after = Column(Text)
    logged_at = Column(DateTime(timezone=True), server_default=func.now())

class DailyNutritionSummary(Base):
    __tablename__ = "daily_nutrition_summary"
    __table_args__ = (
        UniqueConstraint("user_id", "log_date", name="unique_daily_nutrition_log"),
    )
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    log_date = Column(Date, nullable=False)

    had_breakfast = Column(Boolean, default=False)
    had_lunch = Column(Boolean, default=False)
    had_dinner = Column(Boolean, default=False)
    had_snacks = Column(Boolean, default=False)

    glasses_of_water = Column(Integer, CheckConstraint("glasses_of_water >= 0"))

    fruits_consumed = Column(Boolean, default=False)
    vegetables_consumed = Column(Boolean, default=False)
    took_vitamins = Column(Boolean, default=False)
    protein_consumed = Column(Boolean, default=False)
    fiber_consumed = Column(Boolean, default=False)

    notes = Column(Text)
    ai_feedback = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

class MealLog(Base):
    __tablename__ = "meal_logs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    summary_id = Column(Integer, ForeignKey("daily_nutrition_summary.id", ondelete="CASCADE"))

    meal_type = Column(Text, nullable=False)
    # Add check constraint manually for meal_type IN ('breakfast', 'lunch', 'dinner', 'snack')
    __table_args__ = (
        CheckConstraint("meal_type IN ('breakfast', 'lunch', 'dinner', 'snack')"),
    )
    
    meal_time = Column(DateTime(timezone=True), nullable=False)
    meal_description = Column(Text)
    estimated_calories = Column(Integer, CheckConstraint("estimated_calories >= 0"))
    nutrition_score = Column(Integer, CheckConstraint("nutrition_score BETWEEN 1 AND 10"))

    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Podcast(Base):
    __tablename__ = "podcasts"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(Text)
    description = Column(Text)
    audio_url = Column(Text)
    duration_seconds = Column(Integer)
    age_group = Column(Text)
    published_at = Column(Date)

class UserPodcastPlay(Base):
    __tablename__ = "user_podcast_plays"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    podcast_id = Column(Integer, ForeignKey("podcasts.id"))
    played_at = Column(DateTime(timezone=True), server_default=func.now())
    completed = Column(Boolean, default=False)

class MoodEntry(Base):
    __tablename__ = "mood_entries"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    mood = Column(Text, CheckConstraint("mood IN ('happy', 'sad', 'anxious', 'angry', 'neutral')"))
    mood_notes = Column(Text)
    stress_level = Column(Integer, CheckConstraint("stress_level >= 0"))
    recorded_at = Column(DateTime(timezone=True), server_default=func.now())

class ActivitySummary(Base):
    __tablename__ = "activity_summaries"
    __table_args__ = (
        UniqueConstraint("user_id", "summary_date", name="unique_summary_per_day"),
    )
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    summary_date = Column(Date, nullable=False)

    sleep_hours = Column(Numeric(4, 2))
    exercise_minutes = Column(Integer)
    calories_consumed = Column(Integer)
    nutrition_score = Column(Integer, CheckConstraint("nutrition_score BETWEEN 1 AND 10"))

    notes = Column(Text)
    ai_insight = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())