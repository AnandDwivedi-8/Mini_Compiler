#!/usr/bin/env python3
"""
Database Initialization Script for Smart Compiler
Run this to ensure database is properly created
"""

import os
import sys
from datetime import datetime

def init_database():
    """Initialize the database"""
    print("\n" + "="*70)
    print("DATABASE INITIALIZATION".center(70))
    print("="*70 + "\n")
    
    try:
        # Import after path is set
        from app_advanced import app, db, CompilationResult, CompilationHistory
        
        print("✅ Imports successful")
        
        # Create all tables
        with app.app_context():
            db.create_all()
            print("✅ Database tables created/verified")
            
            # Check if tables exist
            inspector = db.inspect(db.engine)
            tables = inspector.get_table_names()
            
            print(f"\n📊 Tables in database:")
            for table in tables:
                print(f"   • {table}")
                columns = inspector.get_columns(table)
                for col in columns[:3]:  # Show first 3 columns
                    print(f"     - {col['name']} ({col['type']})")
                if len(columns) > 3:
                    print(f"     ... and {len(columns)-3} more columns")
            
            # Try to create a test entry
            print(f"\n🧪 Testing database write...")
            test_result = CompilationResult(
                source_code="# Test code",
                status="test"
            )
            db.session.add(test_result)
            db.session.commit()
            print("✅ Test write successful")
            
            # Delete test entry
            db.session.delete(test_result)
            db.session.commit()
            print("✅ Test cleanup successful")
            
            # Get statistics
            result_count = db.session.query(CompilationResult).count()
            history_count = db.session.query(CompilationHistory).count()
            
            print(f"\n📈 Database Statistics:")
            print(f"   • Compilation Results: {result_count}")
            print(f"   • History Records: {history_count}")
            
        print("\n" + "="*70)
        print("✅ DATABASE INITIALIZATION SUCCESSFUL".center(70))
        print("="*70)
        print("\n🚀 You can now run: python app_advanced.py\n")
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}\n")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = init_database()
    sys.exit(0 if success else 1)
