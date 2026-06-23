import os
import requests
import pandas as pd
from datetime import datetime, timedelta
from groq import Groq

# Initialize the free Groq client securely using your new GitHub environment secret
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

# Configure time window (Last 7 days)
DAYS_BACK = 7
cutoff = (datetime.now() - timedelta(days=DAYS_BACK)).strftime('%Y-%m-%dT%H:%M:%S')

BOROUGH_MAP = {
    "1": "MANHATTAN",
    "2": "BRONX",
    "3": "BROOKLYN",
    "4": "QUEENS",
    "5": "STATEN ISLAND"
}

print("🚀 Initiating Hardened NYC-Wide Risk Surveillance Pipeline...")

# ============================================
# PULL DATA SOURCE 1: NYC HOUSING LITIGATIONS
# ============================================
lit_url = "https://data.cityofnewyork.us/resource/59kj-x8nc.json"
lit_params = {"$where": f"caseopendate > '{cutoff}'", "$limit": 500}

try:
    lit_response = requests.get(lit_url, params=lit_params, timeout=20)
    lit_data = lit_response.json()
    
    if isinstance(lit_data, list) and len(lit_data) > 0:
        lit_df = pd.DataFrame(lit_data)
        if 'boroid' in lit_df.columns:
            lit_df['borough_name'] = lit_df['boroid'].astype(str).map(BOROUGH_MAP).fillna(lit_df['boroid'])
        else:
            lit_df['borough_name'] = "UNKNOWN"
        print(f"✅ Housing Litigations Pulled: {len(lit_df)} records found.")
    else:
        lit_df = pd.DataFrame()
        print("ℹ️ Housing Litigations: No new records found for this period.")
except Exception as e:
    lit_df = pd.DataFrame()
    print(f"⚠️ Housing Litigation data pull bypassed: {e}")

# ============================================
# PULL DATA SOURCE 2: NYC DOB VIOLATIONS
# ============================================
viol_url = "https://data.cityofnewyork.us/resource/3h2n-5cm9.json"
viol_params = {"$where": f"issue_date > '{cutoff}'", "$limit": 500}

try:
    viol_response = requests.get(viol_url, params=viol_params, timeout=20)
    viol_data = viol_response.json()
    
    if isinstance(viol_data, list) and len(viol_data) > 0:
        viol_df = pd.DataFrame(viol_data)
        print(f"✅ DOB Violations Pulled: {len(viol_df)} records found.")
    else:
        viol_df = pd.DataFrame()
        print("ℹ️ DOB Violations: No new records found for this period.")
except Exception as e:
    viol_df = pd.DataFrame()
    print(f"⚠️ DOB Violations data pull bypassed: {e}")

# ============================================
# SAFE AGGREGATION ENGINE
# ============================================
total_lit = len(lit_df)
total_viol = len(viol_df)

lit_summary_str = "No active housing court litigations initialized across the metro area this week."
viol_summary_str = "No hazardous structural building violations recorded this week."

if total_lit > 0 and 'borough_name' in lit_df.columns:
    lit_summary_str = lit_df['borough_name'].value_counts().to_string()

if total_viol > 0 and 'boro' in viol_df.columns:
    viol_summary_str = viol_df['boro'].value_counts().to_string()

# ============================================
# AI ANALYSIS AND LINKEDIN GENERATION ENGINE (GROQ LAYER)
# ============================================
analysis_prompt = f"""
You are an expert commercial real estate credit risk intelligence analyst.
Here is this week's raw public records surveillance data for New York City (All 5 Boroughs):

- Total New Housing Court Litigation Cases: {total_lit}
- Breakdown of Litigations by Borough:
{lit_summary_str}

- Total New Department of Buildings (DOB) Structural Violations: {total_viol}
- Breakdown of DOB Violations by Borough:
{viol_summary_str}

Please generate an institutional-grade assessment containing:
1. MARKET RISK INSIGHT: A 2-sentence sharp analysis highlighting which borough is showing the highest operational or legal strain this week and what it indicates to a bridge or multifamily lender. If counts are unusually low or zero, interpret that stability.
2. CRITICAL SIGNAL: Highlight the single most critical structural macro trend from these numbers.
3. SCROLL-STOPPING LINKEDIN POST: Write a professional LinkedIn update (under 170 words). 
   - Start with a bold metric hook line.
   - Use analytical, institutional language (avoid emojis or hype words).
   - Explain what these trailing dataset spikes mean for loan portfolios before they hit servicer reports.
   - Conclude with a question to lenders about their data-verification framework.
   - Include these hashtags exactly: #CREFinance #RealEstateLending #RiskManagement #CommercialRealEstate
"""

try:
    # Using Groq's high-performance, free-tier friendly Llama 3 model
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": analysis_prompt}],
        max_tokens=600,
        temperature=0.7
    )
    report_output = response.choices[0].message.content
    print("\n========================================================")
    print("📋 CRITICAL RISK INTELLIGENCE REPORT: NEW YORK METRO")
    print("========================================================")
    print(report_output)
    print("========================================================")
except Exception as e:
    print(f"❌ AI Analysis generation failed: {e}")
