# normalize_grades.py
import sqlite3

def normalize_all_grades():
    """Make all grades in database consistent"""
    conn = sqlite3.connect('tutoring.db')
    cursor = conn.cursor()
    
    print("🔧 Normalizing all grades in database...")
    
    # 1. First, see all unique grades
    print("\n📋 Current unique grades in database:")
    cursor.execute("SELECT DISTINCT grade FROM sessions ORDER BY grade")
    current_grades = cursor.fetchall()
    
    for grade in current_grades:
        print(f"   - '{grade[0]}'")
    
    # 2. Create a mapping for normalization
    grade_mapping = {
        # Remove any "Grade " prefix and trim
        'Grade 10': '10',
        'Grade 11': '11', 
        'Grade 12': '12',
        '10': '10',
        '11': '11',
        '12': '12',
        # Handle any whitespace
        ' 10 ': '10',
        ' 11 ': '11',
        ' 12 ': '12',
    }
    
    # 3. Update all grades to normalized format
    print("\n🔄 Normalizing grades...")
    updated_count = 0
    
    cursor.execute("SELECT id, grade FROM sessions")
    all_sessions = cursor.fetchall()
    
    for session_id, original_grade in all_sessions:
        # Clean the grade
        cleaned_grade = str(original_grade).strip()
        
        # Remove "Grade " prefix if present
        if cleaned_grade.lower().startswith('grade '):
            cleaned_grade = cleaned_grade[6:].strip()
        
        # Ensure it's just the number
        try:
            # Extract just the numeric part
            import re
            match = re.search(r'\d+', cleaned_grade)
            if match:
                normalized_grade = match.group()
            else:
                normalized_grade = cleaned_grade
        except:
            normalized_grade = cleaned_grade
        
        # Update if different
        if str(original_grade) != normalized_grade:
            cursor.execute(
                "UPDATE sessions SET grade = ? WHERE id = ?",
                (normalized_grade, session_id)
            )
            updated_count += 1
            print(f"   ➡️  ID {session_id}: '{original_grade}' → '{normalized_grade}'")
    
    conn.commit()
    
    # 4. Verify the changes
    print(f"\n✅ Updated {updated_count} records")
    
    print("\n📋 Final unique grades:")
    cursor.execute("SELECT DISTINCT grade FROM sessions ORDER BY grade")
    final_grades = cursor.fetchall()
    
    for grade in final_grades:
        print(f"   - '{grade[0]}'")
    
    # 5. Show sample sessions with Mathematics Grade 10 Group
    print("\n🔍 Testing filter: Mathematics, Grade 10, Group")
    cursor.execute("""
        SELECT id, subject, grade, session_type, start_time, tutor_name,
               max_students, current_students,
               (max_students - current_students) as spots_left
        FROM sessions 
        WHERE subject = 'Mathematics' 
          AND grade = '10' 
          AND session_type = 'group'
          AND is_active = 1
        ORDER BY start_time
    """)
    
    matching_sessions = cursor.fetchall()
    print(f"📊 Found {len(matching_sessions)} matching sessions")
    
    if matching_sessions:
        for session in matching_sessions:
            id, subject, grade, session_type, start_time, tutor_name, max_students, current_students, spots_left = session
            print(f"\n   🆔 ID: {id}")
            print(f"   📚 {subject} Grade {grade}")
            print(f"   👥 {session_type}")
            print(f"   ⏰ {start_time[:16]}")
            print(f"   👨‍🏫 {tutor_name}")
            print(f"   🎟️  {current_students}/{max_students} ({spots_left} spots left)")
    else:
        print("❌ No matching sessions found!")
        
        # Debug: Check what Mathematics sessions exist
        print("\n🔍 All Mathematics sessions:")
        cursor.execute("""
            SELECT id, subject, grade, session_type, start_time 
            FROM sessions 
            WHERE subject LIKE '%Mathematics%'
            ORDER BY grade, start_time
        """)
        math_sessions = cursor.fetchall()
        for session in math_sessions:
            print(f"   - ID {session[0]}: {session[1]} Grade '{session[2]}' ({session[3]})")
    
    conn.close()
    
    print("\n" + "="*60)
    print("✅ Grade normalization complete!")
    print("🔄 Restart your FastAPI server")
    print("📱 Refresh your booking page")
    print("="*60)

if __name__ == "__main__":
    normalize_all_grades()