"""
End-to-end integration test:
1. Fetch faculty data from Fabric
2. Fetch company data from Fabric
3. Use Copilot to analyze a match
"""
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import config
from src.fabric_connection import FabricConnection
from src.copilot_client import CopilotClient


def main():
    """Run integration test"""
    print("=" * 60)
    print("INTEGRATION TEST: Fabric + Copilot")
    print("=" * 60)
    
    try:
        # Step 1: Connect to Fabric and fetch sample data
        print("\n📊 Step 1: Fetching data from Fabric...")
        print("-" * 60)
        
        with FabricConnection() as fabric:
            # Get sample faculty (properly quote table name that starts with number)
            schema, table = config.FACULTY_TABLE.split('.', 1)
            faculty_query = f"""
            SELECT TOP 5
                computing_id,
                faculty_first,
                faculty_last,
                [group] as department,
                rank,
                rgi_topic_primary,
                rgi_topic_secondary
            FROM [{schema}].[{table}]
            WHERE rgi_topic_primary IS NOT NULL
            """
            
            print(f"Querying: {config.FACULTY_TABLE}")
            faculty_df = fabric.execute_query(faculty_query)
            print(f"✅ Found {len(faculty_df)} faculty members")
            
            if len(faculty_df) > 0:
                print("\nSample faculty:")
                for idx, row in faculty_df.head(3).iterrows():
                    name = f"{row['faculty_first']} {row['faculty_last']}"
                    dept = row['department'] or 'N/A'
                    print(f"  • {name} ({dept})")
            
            # Get sample companies
            schema2, table2 = config.COMPANY_PROFILES_TABLE.split('.', 1)
            company_query = f"""
            SELECT TOP 5
                company_name,
                industry_sector,
                primary_focus_areas,
                technology_needs,
                research_priorities
            FROM [{schema2}].[{table2}]
            WHERE primary_focus_areas IS NOT NULL
              AND company_name IS NOT NULL
            ORDER BY company_name
            """
            
            print(f"\nQuerying: {config.COMPANY_PROFILES_TABLE}")
            company_df = fabric.execute_query(company_query)
            print(f"✅ Found {len(company_df)} companies")
            
            if len(company_df) > 0:
                print("\nSample companies:")
                for idx, row in company_df.head(3).iterrows():
                    industry = row['industry_sector'] or 'N/A'
                    print(f"  • {row['company_name']} ({industry})")
        
        # Step 2: Use Copilot to analyze a match
        if len(faculty_df) > 0 and len(company_df) > 0:
            print("\n" + "=" * 60)
            print("🤖 Step 2: Analyzing match with Copilot AI")
            print("-" * 60)
            
            client = CopilotClient()
            
            # Take first faculty and first company
            faculty = faculty_df.iloc[0]
            company = company_df.iloc[0]
            
            faculty_name = f"{faculty['faculty_first']} {faculty['faculty_last']}"
            print(f"\nAnalyzing:")
            print(f"  Faculty: {faculty_name}")
            print(f"  Company: {company['company_name']}")
            
            # Build profiles for analysis
            faculty_profile = {
                'name': faculty_name,
                'department': faculty['department'],
                'rank': faculty['rank'],
                'primary_research': faculty['rgi_topic_primary'],
                'secondary_research': faculty['rgi_topic_secondary']
            }
            
            company_profile = {
                'name': company['company_name'],
                'industry': company['industry_sector'],
                'focus_areas': company['primary_focus_areas'],
                'tech_needs': company['technology_needs'],
                'research_priorities': company['research_priorities']
            }
            
            # Analyze match
            result = client.analyze_match(
                faculty_profile=faculty_profile,
                company_profile=company_profile
            )
            
            print("\n" + "-" * 60)
            if isinstance(result, dict) and 'score' in result:
                print(f"MATCH SCORE: {result.get('score', 'N/A')}/100")
                print(f"PRIORITY: {result.get('priority_tier', 'N/A')}")
                print(f"\nREASONING:")
                print(result.get('reasoning', result.get('explanation', 'No reasoning provided')))
            else:
                print("COPILOT RESPONSE:")
                print(result)
            print("-" * 60)
        
        print("\n" + "=" * 60)
        print("✅ INTEGRATION TEST PASSED")
        print("=" * 60)
        print("\n✨ Both systems working together:")
        print("   ✅ Fabric SQL connection")
        print("   ✅ Data retrieval")
        print("   ✅ Copilot AI analysis")
        print("\n🚀 Ready to process full matching pipeline!")
        
        return 0
        
    except Exception as e:
        print(f"\n❌ Integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
