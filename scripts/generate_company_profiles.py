"""
Generate company profiles from faculty partnerships
Replaces Cells 3-6 from original Databricks notebook
"""
import sys
from pathlib import Path
import time
from datetime import datetime

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import config
from src.fabric_connection import FabricConnection
from src.copilot_client import CopilotClient


def get_existing_company_profiles():
    """Get company names that already have successful profiles."""
    print("\n" + "=" * 60)
    print("CHECKING EXISTING COMPANY PROFILES")
    print("=" * 60)

    schema, table = config.COMPANY_PROFILES_TABLE.split('.', 1)
    query = f"""
    SELECT DISTINCT company_name
    FROM [{schema}].[{table}]
    WHERE company_name IS NOT NULL
      AND status = 'success'
    """

    with FabricConnection() as fabric:
        existing_df = fabric.execute_query(query)

    existing_companies = {
        str(name).strip().lower()
        for name in existing_df["company_name"].dropna().tolist()
        if str(name).strip()
    }
    print(f"✅ Found {len(existing_companies)} existing successful profiles")
    return existing_companies


def extract_companies_from_fabric():
    """Read company names from dbo.company_list table in Fabric"""
    print("=" * 60)
    print("READING COMPANY LIST FROM FABRIC")
    print("=" * 60)
    
    query = """
    SELECT DISTINCT company_name
    FROM [dbo].[company_list]
    WHERE company_name IS NOT NULL 
      AND company_name != ''
    ORDER BY company_name
    """
    
    with FabricConnection() as fabric:
        companies_df = fabric.execute_query(query)
    
    companies_list = companies_df['company_name'].tolist()
    
    print(f"✅ Found {len(companies_list)} companies in company_list table")
    if len(companies_list) > 0:
        print(f"\nSample companies: {companies_list[:10]}")
    
    return companies_list


def generate_company_profile(company_name, client):
    """
    Use Copilot to generate comprehensive company profile
    
    Returns dict with company info, focus areas, tech needs, etc.
    """
    print(f"  Researching: {company_name}")
    
    try:
        profile = client.generate_company_profile(company_name)
        
        # Add metadata
        profile['profile_generated_date'] = datetime.now().isoformat()
        profile['status'] = 'success'
        
        print(f"  ✓ Industry: {profile.get('industry_sector', 'Unknown')}")
        focus_areas = profile.get('primary_focus_areas', [])
        if isinstance(focus_areas, list) and len(focus_areas) > 0:
            print(f"  ✓ Focus: {', '.join(focus_areas[:2])}")
        
        return profile
        
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return {
            "company_name": company_name,
            "description": "Error generating profile",
            "industry_sector": "Unknown",
            "primary_focus_areas": "",
            "technology_needs": "",
            "research_priorities": "",
            "company_size": "Unknown",
            "relevant_keywords": "",
            "profile_generated_date": datetime.now().isoformat(),
            "status": "error"
        }


def save_to_lakehouse(df, filename):
    """
    Save DataFrame to Fabric Lakehouse via ABFS path
    
    Path format: abfss://workspace@onelake.dfs.fabric.microsoft.com/lakehouse.Lakehouse/Files/folder/
    """
    from azure.storage.filedatalake import DataLakeServiceClient
    from azure.identity import DefaultAzureCredential
    import io
    
    # Parse ABFS path from config
    # Example: abfss://eng_dev@onelake.dfs.fabric.microsoft.com/lh_silver.Lakehouse/Files/faculty_ai_profile
    lakehouse_url = config.FABRIC_LAKEHOUSE_PATH
    
    if not lakehouse_url or not lakehouse_url.startswith('abfss://'):
        print(f"⚠️  FABRIC_LAKEHOUSE_PATH not configured or invalid")
        return None
    
    try:
        # Parse the URL
        # abfss://workspace@onelake.dfs.fabric.microsoft.com/lakehouse.Lakehouse/Files/folder
        parts = lakehouse_url.replace('abfss://', '').split('/')
        account_part = parts[0]  # workspace@onelake.dfs.fabric.microsoft.com
        workspace = account_part.split('@')[0]
        account_url = f"https://{account_part.split('@')[1]}"
        
        # Remaining parts: lakehouse.Lakehouse/Files/folder
        path_parts = parts[1:]
        lakehouse_name = path_parts[0]  # lh_silver.Lakehouse
        folder_path = '/'.join(path_parts[1:])  # Files/faculty_ai_profile
        
        print(f"Connecting to OneLake...")
        print(f"  Workspace: {workspace}")
        print(f"  Lakehouse: {lakehouse_name}")
        print(f"  Folder: {folder_path}")
        
        # Create service client with DefaultAzureCredential (uses your Windows login)
        credential = DefaultAzureCredential()
        service_client = DataLakeServiceClient(
            account_url=account_url,
            credential=credential,
            file_system_name=workspace
        )
        
        # Get file system client
        file_system_client = service_client.get_file_system_client(workspace)
        
        # Create full file path
        full_path = f"{lakehouse_name}/{folder_path}/{filename}"
        file_client = file_system_client.get_file_client(full_path)
        
        # Convert DataFrame to CSV string
        csv_buffer = io.StringIO()
        df.to_csv(csv_buffer, index=False)
        csv_data = csv_buffer.getvalue()
        
        # Upload
        print(f"Uploading to: {full_path}")
        file_client.upload_data(csv_data, overwrite=True)
        
        print(f"✅ Saved to Fabric Lakehouse: {full_path}")
        return full_path
        
    except Exception as e:
        print(f"❌ Failed to save to Lakehouse: {e}")
        print(f"   Make sure you're signed into Azure (run: az login)")
        return None


def save_profiles_to_fabric(profiles_list):
    """
    Save company profiles to CSV
    
    Saves to:
    1. Fabric Lakehouse (if path configured in .env)
    2. Local output folder (backup)
    """
    import pandas as pd
    from pathlib import Path
    from datetime import datetime
    
    print("\n" + "=" * 60)
    print("SAVING PROFILES")
    print("=" * 60)
    
    # Convert profiles to DataFrame
    rows = []
    for profile in profiles_list:
        # Convert lists to comma-separated strings
        focus = profile.get('primary_focus_areas', [])
        focus_str = ', '.join(focus) if isinstance(focus, list) else str(focus) if focus else ''
        
        tech = profile.get('technology_needs', [])
        tech_str = ', '.join(tech) if isinstance(tech, list) else str(tech) if tech else ''
        
        research = profile.get('research_priorities', [])
        research_str = ', '.join(research) if isinstance(research, list) else str(research) if research else ''
        
        keywords = profile.get('relevant_keywords', [])
        keywords_str = ', '.join(keywords) if isinstance(keywords, list) else str(keywords) if keywords else ''
        
        rows.append({
            'company_name': profile.get('company_name', ''),
            'description': profile.get('description', ''),
            'industry_sector': profile.get('industry_sector', ''),
            'primary_focus_areas': focus_str,
            'technology_needs': tech_str,
            'research_priorities': research_str,
            'company_size': profile.get('company_size', ''),
            'relevant_keywords': keywords_str,
            'profile_generated_date': profile.get('profile_generated_date', ''),
            'status': profile.get('status', '')
        })
    
    df = pd.DataFrame(rows)
    filename = "company_profiles.csv"
    
    saved_paths = []
    
    # Save to Fabric Lakehouse if ABFS path configured (requires Azure auth)
    # Disabled for now - using local CSV + manual upload workflow
    # if config.FABRIC_LAKEHOUSE_PATH:
    #     lakehouse_result = save_to_lakehouse(df, filename)
    #     if lakehouse_result:
    #         saved_paths.append(lakehouse_result)
    
    # Always save local backup
    output_dir = Path(config.OUTPUT_DIR)
    output_dir.mkdir(exist_ok=True)
    local_path = output_dir / filename
    
    try:
        df.to_csv(local_path, index=False)
        print(f"✅ Local backup: {local_path}")
        saved_paths.append(str(local_path))
    except Exception as e:
        print(f"⚠️  Could not save local backup: {e}")
    
    if saved_paths:
        print(f"\n📊 Ready to load into: {config.COMPANY_PROFILES_TABLE}")
        return saved_paths[0]
    else:
        raise Exception("Failed to save profiles to any location")



def main():
    """Main workflow"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate company profiles from faculty partnerships')
    parser.add_argument('--limit', type=int, default=None, 
                       help='Limit number of companies to process (default: all)')
    parser.add_argument('--skip-existing', action='store_true', default=True,
                       help='Skip companies that already have successful profiles (default: True)')
    parser.add_argument('--force', action='store_true', default=False,
                       help='Force regeneration for all companies (overrides --skip-existing)')
    args = parser.parse_args()
    
    try:
        # Step 1: Read companies from Fabric table
        companies_list = extract_companies_from_fabric()

        # Step 1b: Skip companies with existing successful profiles
        skip_existing = args.skip_existing and not args.force
        if skip_existing:
            existing_companies = get_existing_company_profiles()
            original_count = len(companies_list)
            companies_list = [
                company_name for company_name in companies_list
                if str(company_name).strip().lower() not in existing_companies
            ]
            skipped_count = original_count - len(companies_list)
            print(f"✅ Skipping {skipped_count} companies with existing profiles")
        else:
            print("⚠️  --force enabled: regenerating profiles for all companies")
        
        # Apply limit if specified
        if args.limit:
            print(f"\n⚠️  Processing only first {args.limit} companies (--limit {args.limit})")
            companies_list = companies_list[:args.limit]

        if not companies_list:
            print("\n⚠️  No new companies to process.")
            return 0
        
        # Step 2: Generate profiles using Copilot
        print("\n" + "=" * 60)
        print("GENERATING COMPANY PROFILES WITH AI")
        print("=" * 60)
        print(f"Processing {len(companies_list)} companies...")
        print(f"⏳ Rate limit: {config.RATE_LIMIT_DELAY}s between requests\n")
        
        client = CopilotClient()
        company_profiles = []
        
        for i, company_name in enumerate(companies_list, 1):
            print(f"[{i}/{len(companies_list)}]", end=" ")
            
            profile = generate_company_profile(company_name, client)
            company_profiles.append(profile)
            
            # Rate limiting
            if i < len(companies_list):
                time.sleep(config.RATE_LIMIT_DELAY)
        
        # Step 3: Save to Fabric
        save_profiles_to_fabric(company_profiles)
        
        # Summary
        print("\n" + "=" * 60)
        print("✅ COMPANY PROFILE GENERATION COMPLETE")
        print("=" * 60)
        print(f"Total companies: {len(company_profiles)}")
        success = sum(1 for p in company_profiles if p.get('status') == 'success')
        print(f"Successful: {success}")
        print(f"Errors: {len(company_profiles) - success}")
        print(f"\n📊 Data available in: {config.COMPANY_PROFILES_TABLE}")
        
        return 0
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())