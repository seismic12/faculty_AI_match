"""
Explore table schemas to understand what columns are available
"""
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import config
from src.fabric_connection import FabricConnection


def main():
    """Explore table schemas"""
    print("=" * 60)
    print("TABLE SCHEMA EXPLORER")
    print("=" * 60)
    
    tables = [
        ("Faculty", config.FACULTY_TABLE),
        ("Company Profiles", config.COMPANY_PROFILES_TABLE),
        ("Match Results", config.MATCH_RESULTS_TABLE),
    ]
    
    with FabricConnection() as fabric:
        for display_name, table_name in tables:
            print(f"\n📊 {display_name}: [{table_name}]")
            print("-" * 60)
            
            # Extract schema and table
            schema, table = table_name.split('.', 1)
            
            # Get column info
            query = f"""
            SELECT 
                COLUMN_NAME,
                DATA_TYPE,
                CHARACTER_MAXIMUM_LENGTH,
                IS_NULLABLE
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = ? AND TABLE_NAME = ?
            ORDER BY ORDINAL_POSITION
            """
            
            try:
                columns = fabric.execute_query(query, (schema, table))
                
                if len(columns) == 0:
                    print(f"❌ No columns found (table may not exist)")
                else:
                    print(f"✅ Found {len(columns)} columns:\n")
                    for idx, row in columns.iterrows():
                        col_name = row['COLUMN_NAME']
                        col_type = row['DATA_TYPE']
                        max_len = row['CHARACTER_MAXIMUM_LENGTH']
                        nullable = row['IS_NULLABLE']
                        
                        type_str = col_type
                        if max_len and max_len > 0:
                            type_str += f"({max_len})"
                        
                        null_str = "NULL" if nullable == 'YES' else "NOT NULL"
                        
                        print(f"  {col_name:<40} {type_str:<20} {null_str}")
                
                # Get row count
                count_query = f"SELECT COUNT(*) as cnt FROM [{schema}].[{table}]"
                count_result = fabric.execute_query(count_query)
                row_count = count_result.iloc[0]['cnt']
                print(f"\n📈 Total rows: {row_count:,}")
                
            except Exception as e:
                print(f"❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print("✅ Schema exploration complete")
    print("=" * 60)


if __name__ == "__main__":
    main()
