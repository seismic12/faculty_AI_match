"""
Extract unique companies from faculty partnership columns
Outputs CSV that you can load into dbo.company_list in Fabric
"""
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import config
from src.fabric_connection import FabricConnection


def main():
    """Extract companies and save to CSV"""
    print("=" * 60)
    print("EXTRACTING COMPANIES FROM FACULTY PARTNERSHIPS")
    print("=" * 60)
    
    # Build query to get unique companies from all partner columns
    schema, table = config.FACULTY_TABLE.split('.', 1)
    
    query = f"""
    SELECT DISTINCT company_name
    FROM (
        SELECT core_partner_1 AS company_name FROM [{schema}].[{table}] 
        WHERE core_partner_1 IS NOT NULL AND core_partner_1 != 'No'
        UNION
        SELECT core_partner_2 FROM [{schema}].[{table}] 
        WHERE core_partner_2 IS NOT NULL AND core_partner_2 != 'No'
        UNION
        SELECT core_partner_3 FROM [{schema}].[{table}] 
        WHERE core_partner_3 IS NOT NULL AND core_partner_3 != 'No'
        UNION
        SELECT core_partner_4 FROM [{schema}].[{table}] 
        WHERE core_partner_4 IS NOT NULL AND core_partner_4 != 'No'
        UNION
        SELECT other_partner_1 FROM [{schema}].[{table}] 
        WHERE other_partner_1 IS NOT NULL AND other_partner_1 != 'No'
        UNION
        SELECT other_partner_2 FROM [{schema}].[{table}] 
        WHERE other_partner_2 IS NOT NULL AND other_partner_2 != 'No'
        UNION
        SELECT other_partner_3 FROM [{schema}].[{table}] 
        WHERE other_partner_3 IS NOT NULL AND other_partner_3 != 'No'
        UNION
        SELECT other_partner_4 FROM [{schema}].[{table}] 
        WHERE other_partner_4 IS NOT NULL AND other_partner_4 != 'No'
    ) AS all_companies
    WHERE company_name IS NOT NULL AND company_name != ''
    ORDER BY company_name
    """
    
    with FabricConnection() as fabric:
        companies_df = fabric.execute_query(query)
    
    print(f"✅ Found {len(companies_df)} unique companies")
    print(f"\nSample: {companies_df['company_name'].head(10).tolist()}")
    
    # Save to CSV
    output_dir = Path(config.OUTPUT_DIR)
    output_dir.mkdir(exist_ok=True)
    csv_path = output_dir / "company_list.csv"
    
    companies_df.to_csv(csv_path, index=False)
    print(f"\n✅ Saved to: {csv_path}")
    
    print("\n" + "-" * 60)
    print("📋 NEXT STEPS:")
    print("-" * 60)
    print(f"1. Review/edit {csv_path}")
    print(f"2. Load into Fabric: dbo.company_list")
    print(f"3. Run: python scripts\\generate_company_profiles.py")
    print("-" * 60)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
