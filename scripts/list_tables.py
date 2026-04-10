"""
List all tables available in your Fabric warehouse
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.fabric_connection import FabricConnection


def list_tables():
    """List all tables in the Fabric warehouse"""
    
    print("=" * 60)
    print("FABRIC WAREHOUSE - TABLE EXPLORER")
    print("=" * 60)
    
    with FabricConnection() as fabric:
        # Query to get all tables
        query = """
        SELECT 
            TABLE_SCHEMA,
            TABLE_NAME,
            TABLE_TYPE
        FROM INFORMATION_SCHEMA.TABLES
        ORDER BY TABLE_SCHEMA, TABLE_NAME
        """
        
        print("\n📋 Fetching all tables...")
        tables = fabric.execute_query(query)
        
        if tables.empty:
            print("\n❌ No tables found in the warehouse")
            return
        
        print(f"\n✅ Found {len(tables)} tables:\n")
        
        # Group by schema
        for schema in tables['TABLE_SCHEMA'].unique():
            schema_tables = tables[tables['TABLE_SCHEMA'] == schema]
            print(f"\n📁 Schema: {schema}")
            print("-" * 60)
            
            for _, row in schema_tables.iterrows():
                table_type = row['TABLE_TYPE']
                table_name = row['TABLE_NAME']
                icon = "📊" if table_type == "BASE TABLE" else "👁️"
                print(f"  {icon} {table_name} ({table_type})")
        
        print("\n" + "=" * 60)
        print("💡 To use a table, update .env with:")
        print("   FACULTY_TABLE=schema_name.table_name")
        print("=" * 60)


if __name__ == "__main__":
    list_tables()
