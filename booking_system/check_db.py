import sqlite3
import os
import sys

def check_database_health(db_path='tutoring.db'):
    """
    Comprehensive database health check
    Returns: (is_healthy, issues_found, tables_info)
    """
    issues = []
    tables_info = {}
    
    # Check 1: Does the file exist?
    if not os.path.exists(db_path):
        issues.append(f"ERROR: Database file '{db_path}' does not exist")
        return False, issues, tables_info
    
    # Check 2: Is the file a valid SQLite database?
    try:
        with open(db_path, 'rb') as f:
            header = f.read(16)
            if header != b'SQLite format 3\x00':
                issues.append("ERROR: File is not a valid SQLite database (wrong header)")
                return False, issues, tables_info
    except Exception as e:
        issues.append(f"ERROR: Cannot read database file: {e}")
        return False, issues, tables_info
    
    # Check 3: Can we connect to it?
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
    except Exception as e:
        issues.append(f"ERROR: Cannot connect to database: {e}")
        return False, issues, tables_info
    
    # Check 4: Basic SQL operations
    try:
        # Check if we can query sqlite_master
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        if not tables:
            issues.append("WARNING: Database exists but contains no tables")
            tables_info = {}
        else:
            print(f"OK: Found {len(tables)} table(s)")
            
            # Check each table
            for table_tuple in tables:
                table_name = table_tuple[0]
                table_data = {
                    'row_count': 0,
                    'columns': [],
                    'integrity_ok': True
                }
                
                try:
                    # Get table structure
                    cursor.execute(f"PRAGMA table_info({table_name})")
                    columns = cursor.fetchall()
                    table_data['columns'] = [col[1] for col in columns]
                    
                    # Count rows
                    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                    table_data['row_count'] = cursor.fetchone()[0]
                    
                    # Check table integrity
                    cursor.execute(f"PRAGMA integrity_check({table_name})")
                    integrity_result = cursor.fetchone()
                    if integrity_result and integrity_result[0] != 'ok':
                        table_data['integrity_ok'] = False
                        issues.append(f"WARNING: Table '{table_name}' has integrity issues: {integrity_result[0]}")
                    
                    tables_info[table_name] = table_data
                    
                except sqlite3.Error as e:
                    issues.append(f"ERROR: Error accessing table '{table_name}': {e}")
                    table_data['integrity_ok'] = False
                    tables_info[table_name] = table_data
        
        # Check database integrity
        print("\nRunning database integrity check...")
        cursor.execute("PRAGMA integrity_check")
        integrity = cursor.fetchone()
        if integrity and integrity[0] == 'ok':
            print("OK: Database integrity check passed")
        else:
            issues.append(f"ERROR: Database integrity check failed: {integrity}")
            print(f"ERROR: Integrity issues: {integrity}")
        
        # Check foreign key constraints
        cursor.execute("PRAGMA foreign_key_check")
        fk_issues = cursor.fetchall()
        if fk_issues:
            issues.append("ERROR: Foreign key constraint violations found")
            print("ERROR: Foreign key violations:")
            for issue in fk_issues:
                print(f"   Table: {issue[0]}, Row ID: {issue[1]}, Referenced: {issue[2]}, Parent: {issue[3]}")
        
        # Check schema
        print("\nDatabase Schema:")
        cursor.execute("""
            SELECT type, name, sql 
            FROM sqlite_master 
            WHERE type IN ('table', 'index', 'trigger')
            ORDER BY type, name
        """)
        schema_items = cursor.fetchall()
        
        for item in schema_items:
            print(f"  {item[0]}: {item[1]}")
        
    except sqlite3.Error as e:
        issues.append(f"ERROR: Database query error: {e}")
    
    finally:
        conn.close()
    
    return len(issues) == 0, issues, tables_info

def detailed_table_report(tables_info):
    """Print detailed information about each table"""
    print("\n" + "="*60)
    print("DETAILED TABLE REPORT")
    print("="*60)
    
    for table_name, info in tables_info.items():
        print(f"\nTable: {table_name}")
        print(f"   Rows: {info['row_count']}")
        print(f"   Columns: {', '.join(info['columns'])}")
        
        # Show sample data for small tables
        if info['row_count'] > 0 and info['row_count'] <= 10:
            try:
                conn = sqlite3.connect('tutoring.db')
                cursor = conn.cursor()
                cursor.execute(f"SELECT * FROM {table_name} LIMIT 5")
                rows = cursor.fetchall()
                
                if rows:
                    print(f"   Sample data (first {min(5, len(rows))} rows):")
                    for i, row in enumerate(rows):
                        print(f"     Row {i+1}: {row}")
                conn.close()
            except:
                pass

def export_diagnostic_info(db_path='tutoring.db', output_file='db_diagnostic.txt'):
    """Export diagnostic information to a file"""
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("DATABASE DIAGNOSTIC REPORT\n")
            f.write("="*60 + "\n")
            f.write(f"Database: {db_path}\n")
            f.write(f"File size: {os.path.getsize(db_path) if os.path.exists(db_path) else 'File not found'} bytes\n")
            f.write("\n")
            
            # Run checks and write to file
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Get all tables
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            
            f.write(f"Found {len(tables)} table(s):\n")
            for table_tuple in tables:
                table_name = table_tuple[0]
                f.write(f"\n{'='*40}\n")
                f.write(f"Table: {table_name}\n")
                f.write('='*40 + "\n")
                
                # Get table structure
                cursor.execute(f"PRAGMA table_info({table_name})")
                columns = cursor.fetchall()
                f.write("Columns:\n")
                for col in columns:
                    f.write(f"  {col[1]} ({col[2]})")
                    if col[5]:  # If not null constraint
                        f.write(" NOT NULL")
                    f.write("\n")
                
                # Count rows
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                row_count = cursor.fetchone()[0]
                f.write(f"\nTotal rows: {row_count}\n")
                
                # Get sample data
                if row_count > 0:
                    cursor.execute(f"SELECT * FROM {table_name} LIMIT 10")
                    rows = cursor.fetchall()
                    f.write("\nSample data (first 10 rows):\n")
                    for i, row in enumerate(rows):
                        f.write(f"  Row {i+1}: {row}\n")
            
            # Check integrity
            f.write("\n" + "="*40 + "\n")
            f.write("INTEGRITY CHECK\n")
            f.write("="*40 + "\n")
            cursor.execute("PRAGMA integrity_check")
            integrity = cursor.fetchone()
            f.write(f"Result: {integrity[0]}\n")
            
            conn.close()
        
        print(f"\nDiagnostic report saved to: {output_file}")
        
    except Exception as e:
        print(f"Error exporting report: {e}")

def fix_common_issues(db_path='tutoring.db'):
    """Attempt to fix common database issues"""
    print("\nAttempting to fix common issues...")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 1. Run VACUUM to rebuild database
        print("   Running VACUUM to optimize database...")
        cursor.execute("VACUUM")
        
        # 2. Check and repair if needed
        print("   Checking foreign keys...")
        cursor.execute("PRAGMA foreign_key_check")
        fk_issues = cursor.fetchall()
        if fk_issues:
            print(f"   Found {len(fk_issues)} foreign key issues")
        
        # 3. Update database statistics
        print("   Updating database statistics...")
        cursor.execute("ANALYZE")
        
        conn.commit()
        conn.close()
        print("OK: Maintenance operations completed")
        
    except Exception as e:
        print(f"ERROR: Error during maintenance: {e}")

if __name__ == "__main__":
    print("TUTORING DATABASE DIAGNOSTIC TOOL")
    print("="*60)
    
    db_file = 'tutoring.db'
    
    # Run comprehensive check
    is_healthy, issues, tables_info = check_database_health(db_file)
    
    if is_healthy:
        print("\nDATABASE IS HEALTHY")
    else:
        print(f"\nFOUND {len(issues)} POTENTIAL ISSUE(S):")
        for i, issue in enumerate(issues, 1):
            print(f"{i}. {issue}")
    
    # Show table details
    if tables_info:
        detailed_table_report(tables_info)
    
    # Offer options
    print("\n" + "="*60)
    print("OPTIONS:")
    print("1. Export diagnostic report to file")
    print("2. Attempt automatic fixes")
    print("3. Show specific table data")
    print("4. Exit")
    
    try:
        choice = input("\nSelect option (1-4): ").strip()
        
        if choice == '1':
            export_diagnostic_info(db_file)
        elif choice == '2':
            fix_common_issues(db_file)
        elif choice == '3':
            table_name = input("Enter table name to inspect: ").strip()
            try:
                conn = sqlite3.connect(db_file)
                cursor = conn.cursor()
                
                # Get column names
                cursor.execute(f"PRAGMA table_info({table_name})")
                columns = cursor.fetchall()
                if not columns:
                    print(f"Table '{table_name}' not found or has no columns")
                else:
                    column_names = [col[1] for col in columns]
                    print(f"\n{table_name} - Columns: {column_names}")
                    print("-" * 60)
                    
                    cursor.execute(f"SELECT * FROM {table_name}")
                    rows = cursor.fetchall()
                    print(f"Total rows: {len(rows)}")
                    
                    for i, row in enumerate(rows):
                        print(f"Row {i+1}: {row}")
                
                conn.close()
            except Exception as e:
                print(f"ERROR: {e}")
        
        print("\nDiagnostic complete!")
        
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user")