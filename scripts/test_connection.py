"""
Test Fabric connection and configuration
"""
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import config
from src.fabric_connection import FabricConnection


def main():
    """Test Fabric connection"""
    print("=" * 60)
    print("FABRIC CONNECTION TEST")
    print("=" * 60)
    
    # Validate config
    try:
        config.validate()
        config.print_config()
    except ValueError as e:
        print(f"\n❌ Configuration Error:\n{e}")
        return 1
    
    # Test connection
    print("\n" + "=" * 60)
    print("TESTING CONNECTION")
    print("=" * 60)
    
    try:
        with FabricConnection() as fabric:
            # Test simple query
            test_query = "SELECT @@VERSION AS version"
            result = fabric.execute_query(test_query)
            
            print("\n✅ Connection successful!")
            print(f"\nSQL Server Version:\n{result.iloc[0]['version']}")
            
            # Test table access
            print("\n" + "=" * 60)
            print("CHECKING TABLES")
            print("=" * 60)
            
            tables = [
                (config.FACULTY_TABLE, "Faculty Table"),
                (config.COMPANY_PROFILES_TABLE, "Company Profiles"),
                (config.MATCH_RESULTS_TABLE, "Match Results"),
            ]
            
            for table_name, display_name in tables:
                if '.' not in table_name:
                    print(f"❌ Error: {display_name} ({table_name}) - missing schema prefix")
                    continue
                    
                schema, table = table_name.split('.', 1)
                exists = fabric.table_exists(table, schema)
                status = "✅ Found" if exists else "❌ Not Found"
                print(f"{status}: {display_name} ({table_name})")
            
            print("\n" + "=" * 60)
            print("✅ ALL TESTS PASSED")
            print("=" * 60)
            return 0
            
    except Exception as e:
        print(f"\n❌ Connection failed: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
