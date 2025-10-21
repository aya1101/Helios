-- ============================================================================
-- PSYCHOLOGICAL TESTS SEED DATA
-- ============================================================================
-- This file contains seed data for psychological assessment tests:
-- 1. PHQ-9 (Patient Health Questionnaire) - Depression for adults 18+
-- 2. GAD-7 (Generalized Anxiety Disorder) - Anxiety for adults 18+
-- 3. RCADS-25 (Revised Child Anxiety and Depression Scale) - For youth under 18
-- ============================================================================

BEGIN;

-- ============================================================================
-- TEST 1: PHQ-9 (PATIENT HEALTH QUESTIONNAIRE - DEPRESSION)
-- For adults 18 years and older
-- ============================================================================
-- COMMENTED OUT - PHQ-9 already exists in database
/*
-- 1. Insert PHQ-9 Test
INSERT INTO psychological_tests (test_code, test_name, description, category, total_questions, scoring_method, interpretation_guide)
VALUES (
    'PHQ9',
    'PHQ-9 - Patient Health Questionnaire',
    'Assessment tool for measuring depression severity based on DSM-IV criteria. For adults 18 years and older. Over the last 2 weeks, how often have you been bothered by any of the following problems?',
    'depression',
    9,
    'sum',
    '{
        "age_group": "adult",
        "min_age": 18,
        "instructions": "Select how often you have been bothered by each problem over the last 2 weeks.",
        "ranges": [
            {"min": 0, "max": 4, "level": "minimal", "label": "Minimal depression", "recommendation": "No significant symptoms. Continue maintaining healthy lifestyle."},
            {"min": 5, "max": 9, "level": "mild", "label": "Mild depression", "recommendation": "Monitor symptoms. Consider lifestyle changes: exercise, adequate sleep, social connection."},
            {"min": 10, "max": 14, "level": "moderate", "label": "Moderate depression", "recommendation": "Consult mental health professional. Consider CBT or counseling therapy."},
            {"min": 15, "max": 19, "level": "moderately_severe", "label": "Moderately severe depression", "recommendation": "See mental health professional or psychiatrist immediately. May need therapy and medication."},
            {"min": 20, "max": 27, "level": "severe", "label": "Severe depression", "recommendation": "SEEK MEDICAL HELP IMMEDIATELY. May need inpatient treatment or close monitoring."}
        ]
    }'::jsonb
);

-- Get test_id for PHQ-9
DO $$
DECLARE
    phq9_test_id INT;
BEGIN
    SELECT id INTO phq9_test_id FROM psychological_tests WHERE test_code = 'PHQ9';

    -- 2. Insert PHQ-9 Questions
    INSERT INTO test_questions (test_id, question_number, question_text) VALUES
    (phq9_test_id, 1, 'Little interest or pleasure in doing things'),
    (phq9_test_id, 2, 'Feeling down, depressed, or hopeless'),
    (phq9_test_id, 3, 'Trouble falling or staying asleep, or sleeping too much'),
    (phq9_test_id, 4, 'Feeling tired or having little energy'),
    (phq9_test_id, 5, 'Poor appetite or overeating'),
    (phq9_test_id, 6, 'Feeling bad about yourself or that you are a failure or have let yourself or your family down'),
    (phq9_test_id, 7, 'Trouble concentrating on things, such as reading the newspaper or watching television'),
    (phq9_test_id, 8, 'Moving or speaking so slowly that other people could have noticed. Or being so fidgety or restless that you have been moving around a lot more than usual'),
    (phq9_test_id, 9, 'Thoughts that you would be better off dead, or thoughts of hurting yourself in some way');

    -- 3. Insert Answer Options for all questions (same options for all PHQ-9 questions)
    -- Loop through all questions and add 4 options
    FOR i IN 1..9 LOOP
        INSERT INTO question_options (question_id, option_text, option_value, option_order)
        SELECT 
            q.id,
            opt.text,
            opt.value,
            opt.ord
        FROM test_questions q
        CROSS JOIN (
            VALUES 
                ('Not at all', 0, 1),
                ('Several days', 1, 2),
                ('More than half the days', 2, 3),
                ('Nearly every day', 3, 4)
        ) AS opt(text, value, ord)
        WHERE q.test_id = phq9_test_id AND q.question_number = i;
    END LOOP;

END $$;
*/

-- ============================================================================
-- TEST 2: GAD-7 (GENERALIZED ANXIETY DISORDER)
-- For adults 18 years and older
-- ============================================================================

-- Insert GAD-7 test
INSERT INTO psychological_tests (test_code, test_name, description, category, total_questions, scoring_method, interpretation_guide)
VALUES (
    'GAD7',
    'GAD-7 - Generalized Anxiety Disorder Assessment',
    'A brief measure for assessing generalized anxiety disorder. For adults 18 years and older. Over the last 2 weeks, how often have you been bothered by the following problems?',
    'anxiety',
    7,
    'sum',
    '{
        "age_group": "adult",
        "min_age": 18,
        "instructions": "Select the answer that best describes your experience over the last 2 weeks.",
        "ranges": [
            {"min": 0, "max": 4, "level": "minimal", "label": "Minimal anxiety", "recommendation": "Your anxiety levels appear to be within a normal range. Continue practicing healthy stress management techniques."},
            {"min": 5, "max": 9, "level": "mild", "label": "Mild anxiety", "recommendation": "You are experiencing mild anxiety. Consider practicing relaxation techniques, regular exercise, and maintaining a healthy sleep schedule."},
            {"min": 10, "max": 14, "level": "moderate", "label": "Moderate anxiety", "recommendation": "You are experiencing moderate anxiety. It is recommended to consult with a mental health professional."},
            {"min": 15, "max": 21, "level": "severe", "label": "Severe anxiety", "recommendation": "You are experiencing severe anxiety symptoms. Please seek help from a mental health professional as soon as possible."}
        ]
    }'::jsonb
);

-- Get GAD-7 test_id and insert questions
DO $$
DECLARE
    gad7_test_id INT;
BEGIN
    SELECT id INTO gad7_test_id FROM psychological_tests WHERE test_code = 'GAD7';

    -- Insert GAD-7 Questions
    INSERT INTO test_questions (test_id, question_number, question_text, subscale) VALUES
    (gad7_test_id, 1, 'Feeling nervous, anxious, or on edge', 'anxiety'),
    (gad7_test_id, 2, 'Not being able to stop or control worrying', 'anxiety'),
    (gad7_test_id, 3, 'Worrying too much about different things', 'anxiety'),
    (gad7_test_id, 4, 'Trouble relaxing', 'anxiety'),
    (gad7_test_id, 5, 'Being so restless that it is hard to sit still', 'anxiety'),
    (gad7_test_id, 6, 'Becoming easily annoyed or irritable', 'anxiety'),
    (gad7_test_id, 7, 'Feeling afraid, as if something awful might happen', 'anxiety');

    -- Insert Answer Options for all GAD-7 questions
    FOR i IN 1..7 LOOP
        INSERT INTO question_options (question_id, option_text, option_value, option_order)
        SELECT 
            q.id,
            opt.text,
            opt.value,
            opt.ord
        FROM test_questions q
        CROSS JOIN (
            VALUES 
                ('Not at all', 0, 1),
                ('Several days', 1, 2),
                ('More than half the days', 2, 3),
                ('Nearly every day', 3, 4)
        ) AS opt(text, value, ord)
        WHERE q.test_id = gad7_test_id AND q.question_number = i;
    END LOOP;

END $$;

-- ============================================================================
-- TEST 3: RCADS-25 (REVISED CHILD ANXIETY AND DEPRESSION SCALE)
-- For children and adolescents under 18 years old
-- ============================================================================

-- Insert RCADS-25 test
INSERT INTO psychological_tests (test_code, test_name, description, category, total_questions, scoring_method, interpretation_guide)
VALUES (
    'RCADS25',
    'RCADS-25 - Revised Child Anxiety and Depression Scale',
    'Assessment tool for anxiety and depression symptoms in children and adolescents. For ages 8-17 years old. Please indicate how often each of these things happen to you.',
    'anxiety_depression',
    25,
    'subscale',
    '{
        "age_group": "youth",
        "min_age": 8,
        "max_age": 17,
        "instructions": "Read each sentence and then select the button that shows how often each of these things happen to you. There are no right or wrong answers.",
        "subscales": {
            "separation_anxiety": {
                "name": "Separation Anxiety Disorder",
                "questions": [1, 2, 3, 4, 5],
                "ranges": [
                    {"min": 0, "max": 4, "level": "normal", "label": "Normal range"},
                    {"min": 5, "max": 8, "level": "borderline", "label": "Borderline clinical"},
                    {"min": 9, "max": 15, "level": "clinical", "label": "Clinical range - consider professional evaluation"}
                ]
            },
            "social_phobia": {
                "name": "Social Phobia",
                "questions": [6, 7, 8, 9, 10],
                "ranges": [
                    {"min": 0, "max": 5, "level": "normal", "label": "Normal range"},
                    {"min": 6, "max": 9, "level": "borderline", "label": "Borderline clinical"},
                    {"min": 10, "max": 15, "level": "clinical", "label": "Clinical range - consider professional evaluation"}
                ]
            },
            "generalized_anxiety": {
                "name": "Generalized Anxiety Disorder",
                "questions": [11, 12, 13, 14, 15],
                "ranges": [
                    {"min": 0, "max": 5, "level": "normal", "label": "Normal range"},
                    {"min": 6, "max": 8, "level": "borderline", "label": "Borderline clinical"},
                    {"min": 9, "max": 15, "level": "clinical", "label": "Clinical range - consider professional evaluation"}
                ]
            },
            "panic_disorder": {
                "name": "Panic Disorder",
                "questions": [16, 17, 18, 19, 20],
                "ranges": [
                    {"min": 0, "max": 4, "level": "normal", "label": "Normal range"},
                    {"min": 5, "max": 7, "level": "borderline", "label": "Borderline clinical"},
                    {"min": 8, "max": 15, "level": "clinical", "label": "Clinical range - consider professional evaluation"}
                ]
            },
            "major_depression": {
                "name": "Major Depressive Disorder",
                "questions": [21, 22, 23, 24, 25],
                "ranges": [
                    {"min": 0, "max": 5, "level": "normal", "label": "Normal range"},
                    {"min": 6, "max": 8, "level": "borderline", "label": "Borderline clinical"},
                    {"min": 9, "max": 15, "level": "clinical", "label": "Clinical range - consider professional evaluation"}
                ]
            }
        },
        "total_score_ranges": [
            {"min": 0, "max": 25, "level": "normal", "label": "Normal range", "recommendation": "Your child/teen appears to be functioning well emotionally. Continue to provide support and open communication."},
            {"min": 26, "max": 40, "level": "borderline", "label": "Borderline clinical", "recommendation": "Some areas of concern. Consider monitoring symptoms and discussing with school counselor or healthcare provider."},
            {"min": 41, "max": 75, "level": "clinical", "label": "Clinical range", "recommendation": "Significant symptoms present. Professional evaluation by a child psychologist or psychiatrist is recommended."}
        ]
    }'::jsonb
);

-- Get RCADS-25 test_id and insert questions
DO $$
DECLARE
    rcads_test_id INT;
BEGIN
    SELECT id INTO rcads_test_id FROM psychological_tests WHERE test_code = 'RCADS25';

    -- Insert RCADS-25 Questions
    -- Separation Anxiety (Questions 1-5)
    INSERT INTO test_questions (test_id, question_number, question_text, subscale) VALUES
    (rcads_test_id, 1, 'I worry about being away from my parents', 'separation_anxiety'),
    (rcads_test_id, 2, 'I get scared if I have to sleep on my own', 'separation_anxiety'),
    (rcads_test_id, 3, 'I worry that something awful will happen to someone in my family', 'separation_anxiety'),
    (rcads_test_id, 4, 'I would feel scared if I had to stay away from home overnight', 'separation_anxiety'),
    (rcads_test_id, 5, 'I worry about my parent(s) leaving me', 'separation_anxiety'),
    
    -- Social Phobia (Questions 6-10)
    (rcads_test_id, 6, 'I feel scared when I have to take a test', 'social_phobia'),
    (rcads_test_id, 7, 'I feel afraid that I will make mistakes in front of other people', 'social_phobia'),
    (rcads_test_id, 8, 'I worry about what other people think of me', 'social_phobia'),
    (rcads_test_id, 9, 'I am afraid that other people will think I am stupid', 'social_phobia'),
    (rcads_test_id, 10, 'I get nervous when I talk to new people', 'social_phobia'),
    
    -- Generalized Anxiety (Questions 11-15)
    (rcads_test_id, 11, 'I worry about things', 'generalized_anxiety'),
    (rcads_test_id, 12, 'I worry that something bad will happen to me', 'generalized_anxiety'),
    (rcads_test_id, 13, 'I worry that I will do badly at my school work', 'generalized_anxiety'),
    (rcads_test_id, 14, 'I worry when I think I have done poorly at something', 'generalized_anxiety'),
    (rcads_test_id, 15, 'I worry about making mistakes', 'generalized_anxiety'),
    
    -- Panic Disorder (Questions 16-20)
    (rcads_test_id, 16, 'When I have a problem, I get a funny feeling in my stomach', 'panic_disorder'),
    (rcads_test_id, 17, 'When I have a problem, my heart beats really fast', 'panic_disorder'),
    (rcads_test_id, 18, 'I suddenly start to tremble or shake when there is no reason for this', 'panic_disorder'),
    (rcads_test_id, 19, 'I suddenly feel as if I cannot breathe when there is no reason for this', 'panic_disorder'),
    (rcads_test_id, 20, 'All of a sudden I feel really scared for no reason at all', 'panic_disorder'),
    
    -- Major Depression (Questions 21-25)
    (rcads_test_id, 21, 'I feel sad or empty', 'major_depression'),
    (rcads_test_id, 22, 'Nothing is much fun anymore', 'major_depression'),
    (rcads_test_id, 23, 'I have trouble sleeping', 'major_depression'),
    (rcads_test_id, 24, 'I have problems with my appetite', 'major_depression'),
    (rcads_test_id, 25, 'I feel worthless', 'major_depression');

    -- Insert Answer Options for all RCADS-25 questions (0-3 scale)
    FOR i IN 1..25 LOOP
        INSERT INTO question_options (question_id, option_text, option_value, option_order)
        SELECT 
            q.id,
            opt.text,
            opt.value,
            opt.ord
        FROM test_questions q
        CROSS JOIN (
            VALUES 
                ('Never', 0, 1),
                ('Sometimes', 1, 2),
                ('Often', 2, 3),
                ('Always', 3, 4)
        ) AS opt(text, value, ord)
        WHERE q.test_id = rcads_test_id AND q.question_number = i;
    END LOOP;

END $$;

COMMIT;

-- ============================================================================
-- VERIFICATION
-- ============================================================================
-- Verify all tests were inserted correctly
SELECT 
    pt.test_code,
    pt.test_name,
    pt.category,
    pt.interpretation_guide->>'age_group' as age_group,
    COUNT(DISTINCT tq.id) as num_questions,
    COUNT(qo.id) as total_options
FROM psychological_tests pt
LEFT JOIN test_questions tq ON pt.id = tq.test_id
LEFT JOIN question_options qo ON tq.id = qo.question_id
WHERE pt.test_code IN ('PHQ9', 'GAD7', 'RCADS25')
GROUP BY pt.test_code, pt.test_name, pt.category, pt.interpretation_guide
ORDER BY pt.test_code;

-- ============================================================================
-- SUMMARY
-- ============================================================================
-- This seed file has added 3 psychological tests:
-- 1. PHQ-9: 9 questions for depression (adults 18+) - Score 0-27
-- 2. GAD-7: 7 questions for anxiety (adults 18+) - Score 0-21
-- 3. RCADS-25: 25 questions for anxiety/depression (youth 8-17) - Score 0-75
--             - 5 subscales: Separation Anxiety, Social Phobia, 
--               Generalized Anxiety, Panic Disorder, Major Depression
--
-- Total questions: 41
-- Total options: 164 (4 options per question)
-- Age coverage: Children (8+), Adolescents, Adults (18+)
-- ============================================================================
