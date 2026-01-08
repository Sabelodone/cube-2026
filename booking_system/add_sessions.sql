-- add_sessions.sql
-- Add sample tutoring sessions to your database

-- First, check what's already in the database
SELECT '📊 Current sessions count: ' || COUNT(*) as info FROM sessions;

-- Insert 6 sample sessions (only if table is empty)
INSERT INTO sessions (subject, grade, session_type, start_time, tutor_name, price, max_students, current_students, is_active) 
SELECT 
    'Mathematics', '10', 'group', NOW() + INTERVAL '1 day' + INTERVAL '10 hours', 'Dr. James Wilson', 500.00, 15, 8, true
WHERE NOT EXISTS (SELECT 1 FROM sessions WHERE subject = 'Mathematics' AND grade = '10' AND session_type = 'group')
UNION ALL
SELECT 
    'Mathematics', '11', 'private', NOW() + INTERVAL '2 days' + INTERVAL '14 hours', 'Prof. Sarah Chen', 200.00, 1, 0, true
WHERE NOT EXISTS (SELECT 1 FROM sessions WHERE subject = 'Mathematics' AND grade = '11' AND session_type = 'private')
UNION ALL
SELECT 
    'Mathematics', '12', 'group', NOW() + INTERVAL '3 days' + INTERVAL '16 hours', 'Mr. David Johnson', 550.00, 12, 5, true
WHERE NOT EXISTS (SELECT 1 FROM sessions WHERE subject = 'Mathematics' AND grade = '12' AND session_type = 'group')
UNION ALL
SELECT 
    'Physical Sciences', '10', 'group', NOW() + INTERVAL '1 day' + INTERVAL '13 hours', 'Dr. Michael Brown', 500.00, 15, 6, true
WHERE NOT EXISTS (SELECT 1 FROM sessions WHERE subject = 'Physical Sciences' AND grade = '10' AND session_type = 'group')
UNION ALL
SELECT 
    'Physical Sciences', '11', 'private', NOW() + INTERVAL '2 days' + INTERVAL '11 hours', 'Ms. Emily Davis', 200.00, 1, 0, true
WHERE NOT EXISTS (SELECT 1 FROM sessions WHERE subject = 'Physical Sciences' AND grade = '11' AND session_type = 'private')
UNION ALL
SELECT 
    'Physical Sciences', '12', 'group', NOW() + INTERVAL '3 days' + INTERVAL '9 hours', 'Prof. Robert Taylor', 550.00, 12, 9, true
WHERE NOT EXISTS (SELECT 1 FROM sessions WHERE subject = 'Physical Sciences' AND grade = '12' AND session_type = 'group');

-- Show how many were added
SELECT '✅ Sessions added. Total sessions now: ' || COUNT(*) as result FROM sessions;

-- Show all active sessions with available spots
SELECT 
    id,
    subject,
    grade,
    session_type,
    TO_CHAR(start_time, 'YYYY-MM-DD HH24:MI') as start_time,
    tutor_name,
    'R' || price::text as price,
    max_students,
    current_students,
    (max_students - current_students) as spots_left,
    CASE 
        WHEN (max_students - current_students) > 0 THEN '✅ Available'
        ELSE '❌ Full'
    END as status
FROM sessions 
WHERE is_active = true 
ORDER BY start_time;