"""
INSIGHT GENERATOR - Configuration File
Centralized file path management to avoid path errors

Portfolio Project by Blessing Onyekanna
"""

import os
from pathlib import Path

# Get the project root directory (parent of scripts folder)
PROJECT_ROOT = Path(__file__).parent.parent

# ========================================================================
# DIRECTORY PATHS
# ========================================================================

# Main directories
DATA_DIR = PROJECT_ROOT / "data"
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
REPORTS_DIR = PROJECT_ROOT / "reports"
VISUALIZATIONS_DIR = PROJECT_ROOT / "visualizations"

# ========================================================================
# DATA FILE PATHS
# ========================================================================

# Raw data
RAW_DATA_PATH = DATA_DIR / "ecommerce_raw_data.csv"

# Cleaned data
CLEANED_DATA_PATH = DATA_DIR / "ecommerce_cleaned_data.csv"

# Analysis results
ANALYSIS_RESULTS_PATH = DATA_DIR / "analysis_results.csv"

# ========================================================================
# REPORT PATHS
# ========================================================================

# PDF Report
PDF_REPORT_PATH = REPORTS_DIR / "ecommerce_insights_report.pdf"

# ========================================================================
# VISUALIZATION PATHS
# ========================================================================

# Individual chart files
CHART_REVENUE_TRENDS = VISUALIZATIONS_DIR / "revenue_trends.png"
CHART_CATEGORY_PERFORMANCE = VISUALIZATIONS_DIR / "category_performance.png"
CHART_REGIONAL_ANALYSIS = VISUALIZATIONS_DIR / "regional_analysis.png"
CHART_CUSTOMER_SEGMENTS = VISUALIZATIONS_DIR / "customer_segments.png"
CHART_CORRELATION_MATRIX = VISUALIZATIONS_DIR / "correlation_matrix.png"

# ========================================================================
# ENSURE DIRECTORIES EXIST
# ========================================================================

def create_directories():
    """Create all necessary directories if they don't exist"""
    directories = [DATA_DIR, SCRIPTS_DIR, REPORTS_DIR, VISUALIZATIONS_DIR]
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
    print("✅ All directories verified/created successfully!")

# ========================================================================
# UTILITY FUNCTIONS
# ========================================================================

def get_file_info():
    """Display all configured file paths"""
    print("=" * 70)
    print("INSIGHT GENERATOR - FILE PATH CONFIGURATION")
    print("=" * 70)
    print(f"\n📁 Project Root: {PROJECT_ROOT}")
    print(f"\n📂 Main Directories:")
    print(f"   • Data:           {DATA_DIR}")
    print(f"   • Scripts:        {SCRIPTS_DIR}")
    print(f"   • Reports:        {REPORTS_DIR}")
    print(f"   • Visualizations: {VISUALIZATIONS_DIR}")
    
    print(f"\n📄 Data Files:")
    print(f"   • Raw Data:       {RAW_DATA_PATH}")
    print(f"   • Cleaned Data:   {CLEANED_DATA_PATH}")
    print(f"   • Analysis:       {ANALYSIS_RESULTS_PATH}")
    
    print(f"\n📊 Report Files:")
    print(f"   • PDF Report:     {PDF_REPORT_PATH}")
    
    print(f"\n📈 Visualization Files:")
    print(f"   • Revenue Trends:        {CHART_REVENUE_TRENDS}")
    print(f"   • Category Performance:  {CHART_CATEGORY_PERFORMANCE}")
    print(f"   • Regional Analysis:     {CHART_REGIONAL_ANALYSIS}")
    print(f"   • Customer Segments:     {CHART_CUSTOMER_SEGMENTS}")
    print(f"   • Correlation Matrix:    {CHART_CORRELATION_MATRIX}")
    print("=" * 70)

def check_file_exists(file_path):
    """Check if a file exists"""
    if Path(file_path).exists():
        return True
    return False

# ========================================================================
# RUN WHEN IMPORTED
# ========================================================================

# Automatically create directories when config is imported
create_directories()

# Test the configuration
if __name__ == "__main__":
    get_file_info()
    
    # Check which files currently exist
    print("\n📋 File Status Check:")
    files_to_check = {
        "Raw Data": RAW_DATA_PATH,
        "Cleaned Data": CLEANED_DATA_PATH,
        "Analysis Results": ANALYSIS_RESULTS_PATH,
        "PDF Report": PDF_REPORT_PATH
    }
    
    for name, path in files_to_check.items():
        status = "✅ EXISTS" if check_file_exists(path) else "❌ NOT FOUND"
        print(f"   {name:20s} - {status}")