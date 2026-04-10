"""
Generate faculty-company alignment matches using AI

Reads faculty from dbo.40core_faculty_catalog
Reads companies from dbo.company_profiles
Generates matches for all combinations (skipping existing matches)
Outputs to CSV for loading into dbo.40_core_faculty_company_alignment
"""
import sys
from pathlib import Path
import time
from datetime import datetime
import re
import pandas as pd

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import config
from src.fabric_connection import FabricConnection
from src.copilot_client import CopilotClient


def get_existing_matches():
    """Get list of faculty-company pairs that already have matches"""
    print("=" * 60)
    print("CHECKING EXISTING MATCHES")
    print("=" * 60)
    
    schema, table = config.MATCH_RESULTS_TABLE.split('.', 1)
    
    query = f"""
    SELECT DISTINCT computing_id, company_name
    FROM [{schema}].[{table}]
    WHERE computing_id IS NOT NULL 
      AND company_name IS NOT NULL
    """
    
    with FabricConnection() as fabric:
        existing = fabric.execute_query(query)
    
    # Create set of tuples for fast lookup
    existing_pairs = set(
        zip(existing['computing_id'].str.strip(), 
            existing['company_name'].str.strip())
    )
    
    print(f"✅ Found {len(existing_pairs)} existing matches")
    return existing_pairs


def get_faculty():
    """Get faculty members from Fabric"""
    print("\n" + "=" * 60)
    print("LOADING FACULTY DATA")
    print("=" * 60)
    
    schema, table = config.FACULTY_TABLE.split('.', 1)
    
    query = f"""
    SELECT 
        computing_id,
        faculty_first,
        faculty_last,
        [group] as department,
        rank,
        rgi_topic_primary,
        rgi_topic_secondary,
        uva_lab_primary,
        length_of_service
    FROM [{schema}].[{table}]
    WHERE computing_id IS NOT NULL
      AND faculty_first IS NOT NULL
      AND faculty_last IS NOT NULL
    """
    
    with FabricConnection() as fabric:
        faculty_df = fabric.execute_query(query)
    
    print(f"✅ Loaded {len(faculty_df)} faculty members")
    return faculty_df


def get_companies():
    """Get companies from Fabric"""
    print("\n" + "=" * 60)
    print("LOADING COMPANY DATA")
    print("=" * 60)
    
    schema, table = config.COMPANY_PROFILES_TABLE.split('.', 1)
    
    query = f"""
    SELECT 
        company_name,
        description,
        industry_sector,
        primary_focus_areas,
        technology_needs,
        research_priorities
    FROM [{schema}].[{table}]
    WHERE company_name IS NOT NULL
      AND status = 'success'
    """
    
    with FabricConnection() as fabric:
        companies_df = fabric.execute_query(query)
    
    print(f"✅ Loaded {len(companies_df)} companies")
    return companies_df


def analyze_match(faculty_row, company_row, client):
    """
    Use Copilot AI to analyze faculty-company match
    
    Returns dict with match details
    """
    # Build faculty profile
    faculty_name = f"{faculty_row['faculty_first']} {faculty_row['faculty_last']}"
    faculty_profile = {
        'name': faculty_name,
        'department': faculty_row.get('department', 'N/A'),
        'rank': faculty_row.get('rank', 'N/A'),
        'primary_research': faculty_row.get('rgi_topic_primary', 'N/A'),
        'secondary_research': faculty_row.get('rgi_topic_secondary', 'N/A'),
        'lab': faculty_row.get('uva_lab_primary', 'N/A')
    }
    
    # Build company profile
    company_profile = {
        'name': company_row['company_name'],
        'description': company_row.get('description', 'N/A'),
        'industry': company_row.get('industry_sector', 'N/A'),
        'focus_areas': company_row.get('primary_focus_areas', 'N/A'),
        'tech_needs': company_row.get('technology_needs', 'N/A'),
        'research_priorities': company_row.get('research_priorities', 'N/A')
    }
    
    # Get AI analysis
    result = client.analyze_match(
        faculty_profile=str(faculty_profile),
        company_profile=str(company_profile)
    )
    
    # Build match record
    match = {
        'computing_id': faculty_row['computing_id'],
        'faculty_name': faculty_name,
        'department': faculty_row.get('department', ''),
        'rank': faculty_row.get('rank', ''),
        'years_of_service': faculty_row.get('length_of_service', None),
        'faculty_expertise_primary': faculty_row.get('rgi_topic_primary', ''),
        'faculty_expertise_secondary': faculty_row.get('rgi_topic_secondary', ''),
        'faculty_lab': faculty_row.get('uva_lab_primary', ''),
        'company_name': company_row['company_name'],
        'company_industry': company_row.get('industry_sector', ''),
        'company_description': company_row.get('description', ''),
        'alignment_score': result.get('score', 0),
        'match_strength': result.get('priority', 'Low'),
        'reasoning': result.get('reasoning', ''),
        'collaboration_opportunities': ', '.join(result.get('potential_projects', [])),
        'recommended_action': _get_recommended_action(result.get('score', 0)),
        'key_alignment_factors': ', '.join(result.get('key_strengths', [])),
        'existing_relationship': '',  # Could enhance this later
        'match_generated_date': datetime.now().isoformat(),
        'match_status': 'new'
    }
    
    return match


def _get_recommended_action(score):
    """Determine recommended action based on score"""
    if score >= config.HOT_LEAD_THRESHOLD:
        return 'Immediate outreach - Schedule meeting'
    elif score >= config.PRIORITY_THRESHOLD:
        return 'Priority follow-up - Send introduction email'
    elif score >= config.MEDIUM_THRESHOLD:
        return 'Medium priority - Add to outreach list'
    else:
        return 'Low priority - Monitor for future opportunities'


def save_matches(matches_list):
    """Save matches to CSV for Fabric loading"""
    print("\n" + "=" * 60)
    print("SAVING MATCHES")
    print("=" * 60)
    
    df = pd.DataFrame(matches_list)
    
    # Save to CSV
    output_dir = Path(config.OUTPUT_DIR)
    output_dir.mkdir(exist_ok=True)
    csv_path = output_dir / "faculty_company_matches.csv"
    
    df.to_csv(csv_path, index=False)
    print(f"✅ Saved {len(df)} matches to: {csv_path}")
    
    # Summary by tier
    print("\n" + "-" * 60)
    print("📊 MATCH SUMMARY BY TIER:")
    print("-" * 60)
    
    tier_counts = df['match_strength'].value_counts()
    for tier in ['Hot Lead', 'Priority', 'Medium', 'Low']:
        count = tier_counts.get(tier, 0)
        print(f"  {tier:<12} {count:>4} matches")
    
    print("\n" + "-" * 60)
    print("📋 TO LOAD INTO FABRIC:")
    print("-" * 60)
    print(f"1. Open your Fabric workspace")
    print(f"2. Navigate to {config.MATCH_RESULTS_TABLE}")
    print(f"3. Upload {csv_path.name} using 'Load data'")
    print(f"   (Existing matches were skipped)")
    print("-" * 60)
    
    return csv_path


def _split_csv_values(raw_values):
    """Split repeated and comma-separated CLI values into a flat list."""
    values = []
    for raw in raw_values or []:
        parts = [part.strip() for part in raw.split(",")]
        values.extend([part for part in parts if part])
    return values


def _normalize_text(value):
    """Normalize text for case-insensitive matching."""
    if pd.isna(value):
        return ""
    return re.sub(r"\s+", " ", str(value).strip().lower())


def filter_companies(companies_df, selected_companies):
    """Filter companies to selected company names."""
    selected = _split_csv_values(selected_companies)
    if not selected:
        return companies_df

    normalized_requested = {_normalize_text(name) for name in selected}
    normalized_series = companies_df["company_name"].map(_normalize_text)
    filtered = companies_df[normalized_series.isin(normalized_requested)].copy()

    found = set(normalized_series[normalized_series.isin(normalized_requested)].tolist())
    missing = sorted(name for name in selected if _normalize_text(name) not in found)
    if missing:
        print(f"⚠️  Company names not found: {', '.join(missing)}")

    print(f"✅ Company filter applied: {len(filtered)} selected")
    return filtered


def filter_faculty(faculty_df, selected_faculty):
    """Filter faculty to selected full names or computing IDs."""
    selected = _split_csv_values(selected_faculty)
    if not selected:
        return faculty_df

    full_name_series = (
        faculty_df["faculty_first"].fillna("").astype(str).str.strip()
        + " "
        + faculty_df["faculty_last"].fillna("").astype(str).str.strip()
    )
    normalized_name_series = full_name_series.map(_normalize_text)
    normalized_id_series = faculty_df["computing_id"].map(_normalize_text)

    normalized_requested = {_normalize_text(value) for value in selected}
    mask = normalized_name_series.isin(normalized_requested) | normalized_id_series.isin(normalized_requested)
    filtered = faculty_df[mask].copy()

    found = set(normalized_name_series[mask].tolist()) | set(normalized_id_series[mask].tolist())
    missing = sorted(value for value in selected if _normalize_text(value) not in found)
    if missing:
        print(f"⚠️  Faculty names/IDs not found: {', '.join(missing)}")

    print(f"✅ Faculty filter applied: {len(filtered)} selected")
    return filtered


def main():
    """Main workflow"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate faculty-company alignment matches')
    parser.add_argument('--limit-faculty', type=int, default=None,
                       help='Limit number of faculty to process (for testing)')
    parser.add_argument('--limit-companies', type=int, default=None,
                       help='Limit number of companies to process (for testing)')
    parser.add_argument('--skip-existing', action='store_true', default=True,
                       help='Skip faculty-company pairs that already have matches (default: True)')
    parser.add_argument('--force', action='store_true', default=False,
                       help='Force regeneration of all matches (overrides --skip-existing)')
    parser.add_argument('--companies', action='append', default=None,
                       help='Company name filter (repeatable or comma-separated)')
    parser.add_argument('--faculty', action='append', default=None,
                       help='Faculty full name or computing_id filter (repeatable or comma-separated)')
    args = parser.parse_args()
    
    try:
        # Step 1: Get existing matches to skip
        skip_existing = args.skip_existing and not args.force
        existing_pairs = get_existing_matches() if skip_existing else set()
        
        # Step 2: Load faculty and companies
        faculty_df = get_faculty()
        companies_df = get_companies()

        # Optional selection filters (apply before numeric limits)
        faculty_df = filter_faculty(faculty_df, args.faculty)
        companies_df = filter_companies(companies_df, args.companies)

        if faculty_df.empty:
            print("\n⚠️  No faculty left after filtering. Nothing to process.")
            return 0
        if companies_df.empty:
            print("\n⚠️  No companies left after filtering. Nothing to process.")
            return 0
        
        # Apply limits if specified
        if args.limit_faculty:
            print(f"\n⚠️  Limiting to {args.limit_faculty} faculty (--limit-faculty)")
            faculty_df = faculty_df.head(args.limit_faculty)
        
        if args.limit_companies:
            print(f"⚠️  Limiting to {args.limit_companies} companies (--limit-companies)")
            companies_df = companies_df.head(args.limit_companies)
        
        # Step 3: Generate matches
        print("\n" + "=" * 60)
        print("GENERATING MATCHES WITH AI")
        print("=" * 60)
        
        total_possible = len(faculty_df) * len(companies_df)
        print(f"Total possible matches: {total_possible}")
        print(f"Existing matches to skip: {len(existing_pairs)}")
        print(f"Rate limit: {config.RATE_LIMIT_DELAY}s between requests")
        print()
        
        client = CopilotClient()
        matches = []
        skipped = 0
        processed = 0
        
        for f_idx, faculty_row in faculty_df.iterrows():
            computing_id = str(faculty_row['computing_id']).strip()
            
            for c_idx, company_row in companies_df.iterrows():
                company_name = str(company_row['company_name']).strip()
                
                # Skip if already exists
                if (computing_id, company_name) in existing_pairs:
                    skipped += 1
                    continue
                
                processed += 1
                faculty_name = f"{faculty_row['faculty_first']} {faculty_row['faculty_last']}"
                
                print(f"[{processed}] {faculty_name} × {company_name}")
                
                try:
                    match = analyze_match(faculty_row, company_row, client)
                    matches.append(match)
                    
                    score = match['alignment_score']
                    tier = match['match_strength']
                    print(f"    ✓ Score: {score}/100 | {tier}")
                    
                    # Rate limiting
                    time.sleep(config.RATE_LIMIT_DELAY)
                    
                except Exception as e:
                    print(f"    ❌ Error: {e}")
        
        # Step 4: Save results
        if matches:
            csv_path = save_matches(matches)
        else:
            print("\n⚠️  No new matches generated (all combinations already exist)")
            return 0
        
        # Summary
        print("\n" + "=" * 60)
        print("✅ MATCH GENERATION COMPLETE")
        print("=" * 60)
        print(f"Processed: {processed} new matches")
        print(f"Skipped: {skipped} existing matches")
        print(f"Output: {csv_path}")
        print()
        
        return 0
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
