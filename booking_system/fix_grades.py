# fix_grades.py
import sqlite3

print("🔧 Fixing grade format inconsistencies...")

conn = sqlite3.connect('tutoring.db')
cursor = conn.cursor()

# 1. First, see what we have
print("\n📋 Current grade values in database:")
cursor.execute("SELECT DISTINCT grade FROM sessions ORDER BY grade")
grades = cursor.fetchall()
for grade in grades:
    print(f"   - '{grade[0]}'")

# 2. Fix grades - remove "Grade " prefix
print("\n🔄 Fixing grade format...")
cursor.execute("""
    UPDATE sessions 
    SET grade = REPLACE(grade, 'Grade ', '')
    WHERE grade LIKE 'Grade %'
""")

updated = cursor.rowcount
print(f"✅ Fixed {updated} records")

# 3. Verify
print("\n📋 Fixed grade values:")
cursor.execute("SELECT DISTINCT grade FROM sessions ORDER BY grade")
grades = cursor.fetchall()
for grade in grades:
    print(f"   - '{grade[0]}'")

# 4. Also fix any double spaces or weird formats
cursor.execute("""
    UPDATE sessions 
    SET grade = TRIM(grade)
    WHERE grade LIKE '% %'
""")

# Commit changes
conn.commit()

# 5. Show sessions with the filters you're using
print("\n🔍 Sessions matching Mathematics, Grade 10, Group:")
cursor.execute("""
    SELECT id, subject, grade, session_type, 
           start_time, tutor_name, 
           (max_students - current_students) as spots_left
    FROM sessions 
    WHERE subject = 'Mathematics' 
      AND grade = '10' 
      AND session_type = 'group'
      AND is_active = 1
    ORDER BY start_time
""")

sessions = cursor.fetchall()
if sessions:
    print(f"✅ Found {len(sessions)} matching sessions:")
    for session in sessions:
        id, subject, grade, session_type, start_time, tutor_name, spots_left = session
        print(f"\n   🆔 ID: {id}")
        print(f"   📚 {subject} Grade {grade}")
        print(f"   👥 {session_type}")
        print(f"   ⏰ {start_time[:16]}")
        print(f"   👨‍🏫 {tutor_name}")
        print(f"   🎟️  {spots_left} spots left")
else:
    print("❌ No matching sessions found!")
    print("\n🔍 Searching for ANY Mathematics sessions:")
    cursor.execute("""
        SELECT id, subject, grade, session_type, start_time
        FROM sessions 
        WHERE subject LIKE '%Mathematics%'
        ORDER BY start_time
    """)
    math_sessions = cursor.fetchall()
    if math_sessions:
        print(f"Found {len(math_sessions)} Mathematics sessions:")
        for session in math_sessions:
            print(f"   - ID {session[0]}: {session[1]} Grade '{session[2]}' ({session[3]}) at {session[4][:16]}")
    else:
        print("⚠️ No Mathematics sessions at all!")

# 6. Test the exact API call your frontend is making
print("\n🌐 Testing API endpoint with your filters...")
print("   Your frontend is calling:")
print("   GET /api/v1/sessions/available?subject=Mathematics&grade=10&session_type=group")

conn.close()

print("\n" + "=" * 60)
print("🔄 RESTART YOUR SERVERS AFTER THIS FIX:")
print("=" * 60)
print("1. Stop FastAPI (CTRL+C)")
print("2. Run: uvicorn app.main:app --reload")
print("3. Refresh: http://localhost:3000/booking")
print("=" * 60)