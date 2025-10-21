-- Schema for Psychological Assessment Tests

BEGIN;

-- 1. List of available tests (PHQ-9, GAD-7, DASS-21, etc.)
CREATE TABLE IF NOT EXISTS psychological_tests (
    id SERIAL PRIMARY KEY,
    test_code TEXT UNIQUE NOT NULL,
    test_name TEXT NOT NULL,
    description TEXT,
    category TEXT,
    total_questions INT NOT NULL,
    scoring_method TEXT,
    interpretation_guide JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Test questions bank
CREATE TABLE IF NOT EXISTS test_questions (
    id SERIAL PRIMARY KEY,
    test_id INT REFERENCES psychological_tests(id) ON DELETE CASCADE,
    question_number INT NOT NULL,
    question_text TEXT NOT NULL,
    subscale TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(test_id, question_number)
);

-- 3. Answer options and scores
CREATE TABLE IF NOT EXISTS question_options (
    id SERIAL PRIMARY KEY,
    question_id INT REFERENCES test_questions(id) ON DELETE CASCADE,
    option_text TEXT NOT NULL,
    option_value INT NOT NULL,
    option_order INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. User test sessions history
CREATE TABLE IF NOT EXISTS user_test_sessions (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    test_id INT REFERENCES psychological_tests(id),
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    total_score INT,
    interpretation TEXT,
    severity_level TEXT,
    recommendations TEXT,
    CONSTRAINT check_completed CHECK (completed_at IS NULL OR completed_at >= started_at)
);

-- 5. User test response details
CREATE TABLE IF NOT EXISTS user_test_responses (
    id SERIAL PRIMARY KEY,
    session_id INT REFERENCES user_test_sessions(id) ON DELETE CASCADE,
    question_id INT REFERENCES test_questions(id),
    selected_option_id INT REFERENCES question_options(id),
    score INT NOT NULL,
    answered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(session_id, question_id)
);

-- 6. Subscale scores (for tests like DASS-21)
CREATE TABLE IF NOT EXISTS user_test_subscales (
    id SERIAL PRIMARY KEY,
    session_id INT REFERENCES user_test_sessions(id) ON DELETE CASCADE,
    subscale_name TEXT NOT NULL,
    subscale_score INT NOT NULL,
    severity_level TEXT,
    UNIQUE(session_id, subscale_name)
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_user_test_sessions_user_id ON user_test_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_user_test_sessions_completed ON user_test_sessions(completed_at);
CREATE INDEX IF NOT EXISTS idx_test_questions_test_id ON test_questions(test_id);
CREATE INDEX IF NOT EXISTS idx_user_test_responses_session ON user_test_responses(session_id);

COMMIT;

COMMIT;
