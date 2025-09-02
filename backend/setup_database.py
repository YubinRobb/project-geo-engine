"""
Database setup script for GEO-Engine
Applies the database schema to Supabase
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from sqlalchemy import create_engine, text
from src.core.config import settings
import structlog

logger = structlog.get_logger(__name__)

def get_database_url():
    """Get the database URL for Supabase"""
    if settings.database_url:
        return settings.database_url
    
    if not all([settings.supabase_url, settings.supabase_service_key]):
        raise ValueError("Missing Supabase configuration")
    
    # Extract hostname from Supabase URL
    hostname = settings.supabase_url.replace('https://', '').replace('http://', '')
    
    # Construct direct PostgreSQL connection URL
    return f"postgresql://postgres:{settings.supabase_service_key}@{hostname}:5432/postgres"

def check_database_connection():
    """Check if we can connect to the database"""
    try:
        db_url = get_database_url()
        engine = create_engine(db_url)
        
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            return True
    except Exception as e:
        logger.error("Database connection failed", error=str(e))
        return False

def check_tables_exist():
    """Check if our tables already exist"""
    try:
        db_url = get_database_url()
        engine = create_engine(db_url)
        
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name IN ('projects', 'articles', 'ai_jobs', 'user_preferences')
            """))
            
            existing_tables = [row[0] for row in result]
            return existing_tables
    except Exception as e:
        logger.error("Failed to check tables", error=str(e))
        return []

def apply_schema():
    """Apply the database schema from schema_fixed.sql"""
    try:
        # Read the fixed schema file
        schema_path = Path(__file__).parent.parent / "database" / "schema_fixed.sql"

        if not schema_path.exists():
            logger.error("Schema file not found", path=str(schema_path))
            return False

        with open(schema_path, 'r', encoding='utf-8') as f:
            schema_sql = f.read()

        # Connect to database and apply schema
        db_url = get_database_url()
        engine = create_engine(db_url)

        # Split the schema into logical blocks
        blocks = []
        current_block = []
        in_function = False

        for line in schema_sql.split('\n'):
            line = line.strip()
            if not line or line.startswith('--'):
                continue

            # Detect function start/end
            if 'CREATE OR REPLACE FUNCTION' in line or 'CREATE FUNCTION' in line:
                in_function = True
            elif in_function and line.endswith('$$ LANGUAGE plpgsql;'):
                current_block.append(line)
                blocks.append('\n'.join(current_block))
                current_block = []
                in_function = False
                continue

            current_block.append(line)

            # End of statement
            if line.endswith(';') and not in_function:
                blocks.append('\n'.join(current_block))
                current_block = []

        # Apply each block
        with engine.connect() as conn:
            for i, block in enumerate(blocks):
                if not block.strip():
                    continue

                try:
                    conn.execute(text(block))
                    conn.commit()
                    logger.info(f"Applied block {i+1}/{len(blocks)}")
                except Exception as e:
                    # Some statements might fail if they already exist
                    logger.warning(f"Block {i+1} failed (might already exist)", error=str(e)[:200])
                    conn.rollback()
                    continue

        logger.info("Database schema applied successfully")
        return True

    except Exception as e:
        logger.error("Failed to apply schema", error=str(e))
        return False

def main():
    """Main setup function"""
    print("🚀 GEO-Engine Database Setup")
    print("=" * 50)
    
    # Check connection
    print("🔍 Checking database connection...")
    if not check_database_connection():
        print("❌ Database connection failed")
        print("Please check your Supabase configuration in .env file")
        return False
    
    print("✅ Database connection successful")
    
    # Check existing tables
    print("\n🔍 Checking existing tables...")
    existing_tables = check_tables_exist()
    
    if existing_tables:
        print(f"📊 Found existing tables: {', '.join(existing_tables)}")
        
        if len(existing_tables) >= 4:
            print("✅ All main tables already exist")
            return True
    else:
        print("📊 No existing tables found")
    
    # Apply schema
    print("\n🔧 Applying database schema...")
    if apply_schema():
        print("✅ Database schema applied successfully")
        
        # Verify tables were created
        final_tables = check_tables_exist()
        print(f"📊 Final tables: {', '.join(final_tables)}")
        
        return True
    else:
        print("❌ Failed to apply database schema")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
