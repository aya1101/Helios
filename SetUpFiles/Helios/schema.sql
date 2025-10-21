BEGIN TRANSACTION;

-- User account info
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    date_of_birth DATE,
    gender TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- User's interactions with Chat Bot history
CREATE TABLE IF NOT EXISTS health_assistant_sessions (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    message TEXT,
    response TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Known symptoms for AI Model Input 
CREATE TABLE IF NOT EXISTS symptoms (
    id SERIAL PRIMARY KEY,
    name TEXT UNIQUE NOT NULL,
    description TEXT
);

-- User's self-reported symptoms
CREATE TABLE IF NOT EXISTS user_symptom_entries (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    symptom_id INT REFERENCES symptoms(id),
    intensity INT CHECK (intensity BETWEEN 1 AND 10),
    reported_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Minigame's metadata
CREATE TABLE IF NOT EXISTS minigames (
    id SERIAL PRIMARY KEY,
    title TEXT,
    description TEXT,
    difficulty_level TEXT,
    target_age_group TEXT
);

-- User's game sessions history
CREATE TABLE IF NOT EXISTS user_game_sessions (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    game_id INT REFERENCES minigames(id),
    score INT,
    duration_seconds INT,
    played_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- User's sleeping data history
CREATE TABLE IF NOT EXISTS sleep_logs (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    sleep_start TIMESTAMP,
    sleep_end TIMESTAMP,
    sleep_quality INT CHECK (sleep_quality BETWEEN 1 AND 10),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- User's exercise data history
CREATE TABLE IF NOT EXISTS exercise_logs (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    exercise_type TEXT NOT NULL,
    duration_minutes INT CHECK (duration_minutes > 0),
    intensity_level TEXT CHECK (intensity_level IN ('low', 'moderate', 'high')),
    calories_burned INT,
    mood_after TEXT,
    logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- User's nutrition data history
CREATE TABLE IF NOT EXISTS daily_nutrition_summary (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    log_date DATE NOT NULL,

    had_breakfast BOOLEAN DEFAULT FALSE,
    had_lunch BOOLEAN DEFAULT FALSE,
    had_dinner BOOLEAN DEFAULT FALSE,
    had_snacks BOOLEAN DEFAULT FALSE,

    glasses_of_water INT CHECK (glasses_of_water >= 0),
    
    fruits_consumed BOOLEAN DEFAULT FALSE,
    vegetables_consumed BOOLEAN DEFAULT FALSE,
    took_vitamins BOOLEAN DEFAULT FALSE,
    protein_consumed BOOLEAN DEFAULT FALSE,
    fiber_consumed BOOLEAN DEFAULT FALSE,

    notes TEXT,
    ai_feedback TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_daily_nutrition_log UNIQUE (user_id, log_date)
);

CREATE TABLE IF NOT EXISTS meal_logs (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    summary_id INT REFERENCES daily_nutrition_summary(id) ON DELETE CASCADE,
    
    meal_type TEXT NOT NULL CHECK (meal_type IN ('breakfast', 'lunch', 'dinner', 'snack')),
    meal_time TIMESTAMP NOT NULL,
    meal_description TEXT,
    estimated_calories INT CHECK (estimated_calories >= 0), 
    nutrition_score INT CHECK (nutrition_score BETWEEN 1 AND 10), -- Or can be text-based (Not Good, Good, etc.)

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Podacast's metadata
CREATE TABLE IF NOT EXISTS podcasts (
    id SERIAL PRIMARY KEY,
    title TEXT,
    description TEXT,
    audio_url TEXT,
    duration_seconds INT,
    age_group TEXT,
    published_at DATE
);

-- User's podcast listening history
CREATE TABLE IF NOT EXISTS user_podcast_plays (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    podcast_id INT REFERENCES podcasts(id),
    played_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed BOOLEAN DEFAULT FALSE
);

-- User's mood and stress entries
CREATE TABLE IF NOT EXISTS mood_entries (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    mood TEXT CHECK (mood IN ('happy', 'sad', 'anxious', 'angry', 'neutral')),
    mood_notes TEXT,
    stress_level INT CHECK (stress_level >= 0), -- Receive from wearables (e.g. Smart watch)
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- User's activity summary
CREATE TABLE IF NOT EXISTS activity_summaries (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    summary_date DATE NOT NULL,

    sleep_hours NUMERIC(4, 2),
    exercise_minutes INT,
    calories_consumed INT,
    nutrition_score INT CHECK (nutrition_score BETWEEN 1 AND 10),

    notes TEXT,
    ai_insight TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_summary_per_day UNIQUE (user_id, summary_date)
);

COMMIT;

