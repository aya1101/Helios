-- ============================================================================
-- ADDITIONAL PSYCHOLOGICAL TESTS SEED DATA
-- ============================================================================
-- This file contains seed data for multiple psychological assessment tests:
-- 1. GAD-7 (Generalized Anxiety Disorder 7-item scale)
-- 2. PSS-10 (Perceived Stress Scale - 10 items)
-- 3. RSES (Rosenberg Self-Esteem Scale - 10 items)
-- 4. ISI (Insomnia Severity Index - 7 items)
-- ============================================================================

-- ============================================================================
-- TEST 1: GAD-7 (GENERALIZED ANXIETY DISORDER)
-- ============================================================================

-- Insert GAD-7 test
INSERT INTO psychological_tests (test_code, test_name, description, total_questions, category, scoring_method, interpretation_guide)
VALUES (
    'GAD7',
    'GAD-7 - Generalized Anxiety Disorder Assessment',
    'A brief measure for assessing generalized anxiety disorder. Over the last 2 weeks, how often have you been bothered by the following problems?',
    7,
    'anxiety',
    'sum',
    '{"instructions": "Please select the answer that best describes your experience.", "ranges": [
        {"min": 0, "max": 4, "severity": "minimal", "description": "Minimal anxiety", "recommendation": "Your anxiety levels appear to be within a normal range. Continue practicing healthy stress management techniques."},
        {"min": 5, "max": 9, "severity": "mild", "description": "Mild anxiety", "recommendation": "You are experiencing mild anxiety. Consider practicing relaxation techniques, regular exercise, and maintaining a healthy sleep schedule."},
        {"min": 10, "max": 14, "severity": "moderate", "description": "Moderate anxiety", "recommendation": "You are experiencing moderate anxiety. It is recommended to consult with a mental health professional."},
        {"min": 15, "max": 21, "severity": "severe", "description": "Severe anxiety", "recommendation": "You are experiencing severe anxiety symptoms. Please seek help from a mental health professional as soon as possible."}
    ]}'::jsonb
);

-- Insert GAD-7 questions
INSERT INTO test_questions (test_id, question_number, question_text, subscale)
VALUES 
    ((SELECT id FROM psychological_tests WHERE test_code = 'GAD7'), 1, 'Feeling nervous, anxious, or on edge', 'anxiety'),
    ((SELECT id FROM psychological_tests WHERE test_code = 'GAD7'), 2, 'Not being able to stop or control worrying', 'anxiety'),
    ((SELECT id FROM psychological_tests WHERE test_code = 'GAD7'), 3, 'Worrying too much about different things', 'anxiety'),
    ((SELECT id FROM psychological_tests WHERE test_code = 'GAD7'), 4, 'Trouble relaxing', 'anxiety'),
    ((SELECT id FROM psychological_tests WHERE test_code = 'GAD7'), 5, 'Being so restless that it''s hard to sit still', 'anxiety'),
    ((SELECT id FROM psychological_tests WHERE test_code = 'GAD7'), 6, 'Becoming easily annoyed or irritable', 'anxiety'),
    ((SELECT id FROM psychological_tests WHERE test_code = 'GAD7'), 7, 'Feeling afraid as if something awful might happen', 'anxiety');

-- Insert GAD-7 options (same for all questions)
DO $$
DECLARE
    q_id INTEGER;
BEGIN
    FOR q_id IN 
        SELECT id FROM test_questions 
        WHERE test_id = (SELECT id FROM psychological_tests WHERE test_code = 'GAD7')
    LOOP
        INSERT INTO question_options (question_id, option_text, option_value, option_order)
        VALUES 
            (q_id, 'Not at all', 0, 1),
            (q_id, 'Several days', 1, 2),
            (q_id, 'More than half the days', 2, 3),
            (q_id, 'Nearly every day', 3, 4);
    END LOOP;
END $$;

-- ============================================================================
-- TEST 2: PSS-10 (PERCEIVED STRESS SCALE)
-- ============================================================================

-- Insert PSS-10 test
INSERT INTO psychological_tests (test_code, test_name, description, total_questions, category, scoring_method, interpretation_guide)
VALUES (
    'PSS10',
    'PSS-10 - Perceived Stress Scale',
    'A psychological instrument for measuring the perception of stress. Questions ask about your feelings and thoughts during the last month.',
    10,
    'stress',
    'sum',
    '{"instructions": "In each case, please indicate how often you felt or thought a certain way.", "reverse_scored": [4, 5, 7, 8], "ranges": [
        {"min": 0, "max": 13, "severity": "low", "description": "Low perceived stress", "recommendation": "You are managing stress well. Continue with your current stress management strategies."},
        {"min": 14, "max": 26, "severity": "moderate", "description": "Moderate perceived stress", "recommendation": "You are experiencing moderate stress. Consider stress-reduction techniques such as meditation or exercise."},
        {"min": 27, "max": 40, "severity": "high", "description": "High perceived stress", "recommendation": "You are experiencing high stress levels. Please consider seeking support from a mental health professional."}
    ]}'::jsonb
);

-- Insert PSS-10 questions
INSERT INTO test_questions (test_id, question_number, question_text, question_type, is_reversed)
VALUES 
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'PSS10'), 1, 'In the last month, how often have you been upset because of something that happened unexpectedly?', 'single_choice', FALSE),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'PSS10'), 2, 'In the last month, how often have you felt that you were unable to control the important things in your life?', 'single_choice', FALSE),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'PSS10'), 3, 'In the last month, how often have you felt nervous and stressed?', 'single_choice', FALSE),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'PSS10'), 4, 'In the last month, how often have you felt confident about your ability to handle your personal problems?', 'single_choice', TRUE),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'PSS10'), 5, 'In the last month, how often have you felt that things were going your way?', 'single_choice', TRUE),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'PSS10'), 6, 'In the last month, how often have you found that you could not cope with all the things that you had to do?', 'single_choice', FALSE),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'PSS10'), 7, 'In the last month, how often have you been able to control irritations in your life?', 'single_choice', TRUE),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'PSS10'), 8, 'In the last month, how often have you felt that you were on top of things?', 'single_choice', TRUE),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'PSS10'), 9, 'In the last month, how often have you been angered because of things that were outside of your control?', 'single_choice', FALSE),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'PSS10'), 10, 'In the last month, how often have you felt difficulties were piling up so high that you could not overcome them?', 'single_choice', FALSE);

-- Insert PSS-10 options (same for all questions)
DO $$
DECLARE
    q_id INTEGER;
BEGIN
    FOR q_id IN 
        SELECT question_id FROM test_questions 
        WHERE test_id = (SELECT test_id FROM psychological_tests WHERE test_code = 'PSS10')
    LOOP
        INSERT INTO question_options (question_id, option_text, option_value, display_order)
        VALUES 
            (q_id, 'Never', 0, 1),
            (q_id, 'Almost never', 1, 2),
            (q_id, 'Sometimes', 2, 3),
            (q_id, 'Fairly often', 3, 4),
            (q_id, 'Very often', 4, 5);
    END LOOP;
END $$;

-- Insert PSS-10 scoring interpretation
INSERT INTO test_subscales (test_id, subscale_name, calculation_method, min_score, max_score, interpretation)
VALUES 
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'PSS10'), 'Low Stress', 'sum_with_reverse', 0, 13, 
     '{"severity": "low", "description": "Low perceived stress", "recommendation": "You are managing stress well. Continue with your current stress management strategies and maintain a healthy work-life balance."}'),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'PSS10'), 'Moderate Stress', 'sum_with_reverse', 14, 26, 
     '{"severity": "moderate", "description": "Moderate perceived stress", "recommendation": "You are experiencing moderate levels of stress. Consider incorporating stress-reduction techniques such as meditation, exercise, or talking to someone you trust. If stress persists, consider professional support."}'),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'PSS10'), 'High Stress', 'sum_with_reverse', 27, 40, 
     '{"severity": "high", "description": "High perceived stress", "recommendation": "You are experiencing high levels of stress. It is recommended to seek support from a mental health professional who can help you develop effective coping strategies. Consider lifestyle changes that may reduce your stress levels."}'
);

-- ============================================================================
-- TEST 3: RSES (ROSENBERG SELF-ESTEEM SCALE)
-- ============================================================================

-- Insert RSES test
INSERT INTO psychological_tests (test_code, test_name, description, instructions, total_questions, test_type, category)
VALUES (
    'RSES',
    'RSES - Rosenberg Self-Esteem Scale',
    'A widely used self-report instrument for evaluating individual self-esteem. It measures global self-worth by measuring both positive and negative feelings about the self.',
    'Below is a list of statements dealing with your general feelings about yourself. Please indicate how strongly you agree or disagree with each statement.',
    10,
    'self_report',
    'self_esteem'
);

-- Insert RSES questions
INSERT INTO test_questions (test_id, question_number, question_text, question_type, is_reversed)
VALUES 
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'RSES'), 1, 'I feel that I am a person of worth, at least on an equal plane with others', 'single_choice', FALSE),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'RSES'), 2, 'I feel that I have a number of good qualities', 'single_choice', FALSE),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'RSES'), 3, 'All in all, I am inclined to feel that I am a failure', 'single_choice', TRUE),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'RSES'), 4, 'I am able to do things as well as most other people', 'single_choice', FALSE),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'RSES'), 5, 'I feel I do not have much to be proud of', 'single_choice', TRUE),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'RSES'), 6, 'I take a positive attitude toward myself', 'single_choice', FALSE),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'RSES'), 7, 'On the whole, I am satisfied with myself', 'single_choice', FALSE),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'RSES'), 8, 'I wish I could have more respect for myself', 'single_choice', TRUE),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'RSES'), 9, 'I certainly feel useless at times', 'single_choice', TRUE),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'RSES'), 10, 'At times I think I am no good at all', 'single_choice', TRUE);

-- Insert RSES options (same for all questions)
DO $$
DECLARE
    q_id INTEGER;
BEGIN
    FOR q_id IN 
        SELECT question_id FROM test_questions 
        WHERE test_id = (SELECT test_id FROM psychological_tests WHERE test_code = 'RSES')
    LOOP
        INSERT INTO question_options (question_id, option_text, option_value, display_order)
        VALUES 
            (q_id, 'Strongly disagree', 1, 1),
            (q_id, 'Disagree', 2, 2),
            (q_id, 'Agree', 3, 3),
            (q_id, 'Strongly agree', 4, 4);
    END LOOP;
END $$;

-- Insert RSES scoring interpretation
INSERT INTO test_subscales (test_id, subscale_name, calculation_method, min_score, max_score, interpretation)
VALUES 
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'RSES'), 'Low Self-Esteem', 'sum_with_reverse', 10, 20, 
     '{"severity": "low", "description": "Low self-esteem", "recommendation": "You may be experiencing low self-esteem, which can affect many areas of your life. Consider working with a therapist or counselor who can help you develop a more positive self-image. Self-compassion exercises and cognitive behavioral techniques may be helpful."}'),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'RSES'), 'Moderate Self-Esteem', 'sum_with_reverse', 21, 30, 
     '{"severity": "moderate", "description": "Moderate self-esteem", "recommendation": "Your self-esteem is in the moderate range. While you have some positive self-regard, there may be areas where you could benefit from building more confidence. Consider identifying your strengths and practicing self-compassion."}'),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'RSES'), 'High Self-Esteem', 'sum_with_reverse', 31, 40, 
     '{"severity": "high", "description": "High self-esteem", "recommendation": "You have healthy self-esteem. Continue to maintain this positive self-regard while also staying open to growth and self-improvement. Remember to balance confidence with humility and empathy for others."}'
);

-- ============================================================================
-- TEST 4: ISI (INSOMNIA SEVERITY INDEX)
-- ============================================================================

-- Insert ISI test
INSERT INTO psychological_tests (test_code, test_name, description, instructions, total_questions, test_type, category)
VALUES (
    'ISI',
    'ISI - Insomnia Severity Index',
    'A brief instrument designed to assess the nature, severity, and impact of insomnia. The ISI is a reliable and valid instrument to quantify perceived insomnia severity.',
    'Please rate the current (last 2 weeks) severity of your insomnia problem(s). For each question, please select the number that best describes your answer.',
    7,
    'self_report',
    'sleep'
);

-- Insert ISI questions
INSERT INTO test_questions (test_id, question_number, question_text, question_type)
VALUES 
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'ISI'), 1, 'Difficulty falling asleep', 'single_choice'),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'ISI'), 2, 'Difficulty staying asleep', 'single_choice'),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'ISI'), 3, 'Problem waking up too early', 'single_choice'),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'ISI'), 4, 'How satisfied/dissatisfied are you with your current sleep pattern?', 'single_choice'),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'ISI'), 5, 'How noticeable to others do you think your sleeping problem is in terms of impairing the quality of your life?', 'single_choice'),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'ISI'), 6, 'How worried/distressed are you about your current sleep problem?', 'single_choice'),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'ISI'), 7, 'To what extent do you consider your sleep problem to interfere with your daily functioning?', 'single_choice');

-- Insert ISI options for questions 1-3
DO $$
DECLARE
    q_id INTEGER;
BEGIN
    FOR q_id IN 
        SELECT question_id FROM test_questions 
        WHERE test_id = (SELECT test_id FROM psychological_tests WHERE test_code = 'ISI')
        AND question_number IN (1, 2, 3)
    LOOP
        INSERT INTO question_options (question_id, option_text, option_value, display_order)
        VALUES 
            (q_id, 'None', 0, 1),
            (q_id, 'Mild', 1, 2),
            (q_id, 'Moderate', 2, 3),
            (q_id, 'Severe', 3, 4),
            (q_id, 'Very severe', 4, 5);
    END LOOP;
END $$;

-- Insert ISI options for question 4
INSERT INTO question_options (question_id, option_text, option_value, display_order)
SELECT question_id, 'Very satisfied', 0, 1
FROM test_questions 
WHERE test_id = (SELECT test_id FROM psychological_tests WHERE test_code = 'ISI') AND question_number = 4
UNION ALL
SELECT question_id, 'Satisfied', 1, 2
FROM test_questions 
WHERE test_id = (SELECT test_id FROM psychological_tests WHERE test_code = 'ISI') AND question_number = 4
UNION ALL
SELECT question_id, 'Neutral', 2, 3
FROM test_questions 
WHERE test_id = (SELECT test_id FROM psychological_tests WHERE test_code = 'ISI') AND question_number = 4
UNION ALL
SELECT question_id, 'Dissatisfied', 3, 4
FROM test_questions 
WHERE test_id = (SELECT test_id FROM psychological_tests WHERE test_code = 'ISI') AND question_number = 4
UNION ALL
SELECT question_id, 'Very dissatisfied', 4, 5
FROM test_questions 
WHERE test_id = (SELECT test_id FROM psychological_tests WHERE test_code = 'ISI') AND question_number = 4;

-- Insert ISI options for questions 5-7
DO $$
DECLARE
    q_id INTEGER;
BEGIN
    FOR q_id IN 
        SELECT question_id FROM test_questions 
        WHERE test_id = (SELECT test_id FROM psychological_tests WHERE test_code = 'ISI')
        AND question_number IN (5, 6, 7)
    LOOP
        INSERT INTO question_options (question_id, option_text, option_value, display_order)
        VALUES 
            (q_id, 'Not at all', 0, 1),
            (q_id, 'A little', 1, 2),
            (q_id, 'Somewhat', 2, 3),
            (q_id, 'Much', 3, 4),
            (q_id, 'Very much', 4, 5);
    END LOOP;
END $$;

-- Insert ISI scoring interpretation
INSERT INTO test_subscales (test_id, subscale_name, calculation_method, min_score, max_score, interpretation)
VALUES 
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'ISI'), 'No Insomnia', 'sum', 0, 7, 
     '{"severity": "none", "description": "No clinically significant insomnia", "recommendation": "You do not appear to have significant insomnia. Continue maintaining good sleep hygiene practices such as keeping a regular sleep schedule and creating a comfortable sleep environment."}'),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'ISI'), 'Subthreshold Insomnia', 'sum', 8, 14, 
     '{"severity": "subthreshold", "description": "Subthreshold insomnia", "recommendation": "You may be experiencing mild sleep difficulties. Consider improving your sleep hygiene: maintain a consistent sleep schedule, limit screen time before bed, avoid caffeine in the evening, and create a relaxing bedtime routine."}'),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'ISI'), 'Moderate Insomnia', 'sum', 15, 21, 
     '{"severity": "moderate", "description": "Moderate clinical insomnia", "recommendation": "You are experiencing moderate insomnia symptoms. It is recommended to consult with a healthcare provider or sleep specialist. Cognitive Behavioral Therapy for Insomnia (CBT-I) has been shown to be highly effective for treating insomnia."}'),
    ((SELECT test_id FROM psychological_tests WHERE test_code = 'ISI'), 'Severe Insomnia', 'sum', 22, 28, 
     '{"severity": "severe", "description": "Severe clinical insomnia", "recommendation": "You are experiencing severe insomnia symptoms that are significantly impacting your quality of life. It is strongly recommended to seek help from a healthcare provider or sleep specialist as soon as possible. Treatment options may include CBT-I, medication, or other interventions."}'
);

-- ============================================================================
-- SUMMARY
-- ============================================================================
-- This seed file has added 4 psychological tests:
-- 1. GAD-7: 7 questions for anxiety assessment (score 0-21)
-- 2. PSS-10: 10 questions for stress assessment (score 0-40)
-- 3. RSES: 10 questions for self-esteem assessment (score 10-40)
-- 4. ISI: 7 questions for insomnia assessment (score 0-28)
--
-- Total questions added: 34
-- Total options added: varies by test
-- All tests include proper scoring interpretation ranges
-- ============================================================================
