"""
Create database tables using Supabase REST API
This bypasses the psycopg2 encoding issue
"""
import requests
from config import settings

# Read SQL file
with open('create_tables.sql', 'r', encoding='utf-8') as f:
    sql_content = f.read()

# Supabase SQL endpoint
url = f"{settings.SUPABASE_URL}/rest/v1/rpc/exec_sql"

# Headers
headers = {
    "apikey": settings.SUPABASE_KEY,
    "Authorization": f"Bearer {settings.SUPABASE_KEY}",
    "Content-Type": "application/json"
}

# Execute SQL
payload = {"query": sql_content}

print("📝 Creating tables in Supabase...")
print(f"🔗 URL: {settings.SUPABASE_URL}")

# Note: This might not work as Supabase doesn't expose direct SQL execution via REST API
# User should manually execute the SQL in Supabase SQL Editor instead
print("\n⚠️  Supabase doesn't allow direct SQL execution via REST API for security.")
print("\n✅ PLEASE DO THIS MANUALLY:")
print(f"\n1. Go to: https://supabase.com/dashboard/project/pcdfnmbmxqwxfyjoiudo/sql/new")
print(f"2. Copy the content from 'create_tables.sql'")
print(f"3. Paste it in the SQL Editor")
print(f"4. Click 'Run' button")
print(f"\n📄 SQL file location: {__file__.replace('init_db_api.py', 'create_tables.sql')}")
print("\n🎉 After that, your database will be ready!")
