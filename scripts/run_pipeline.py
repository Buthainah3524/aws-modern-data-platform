#!/usr/bin/env python3
"""
Main Pipeline Runner
Executes complete ETL pipeline end-to-end
"""

import sys
import os
from datetime import datetime

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 80)
    print(f"  {text}")
    print("=" * 80)

def run_step(step_name, function):
    """Run a pipeline step with error handling"""
    print_header(f"STEP: {step_name}")
    print(f"Started: {datetime.now()}")
    
    try:
        result = function()
        print(f"\n✓ {step_name} completed successfully")
        return True
    except Exception as e:
        print(f"\n✗ {step_name} failed: {e}")
        return False

def main():
    """Main pipeline execution"""
    
    print_header("AWS DATA PLATFORM - BATCH PIPELINE")
    print(f"Execution started: {datetime.now()}")
    print(f"Project root: {project_root}")
    
    # Step 1: Generate Sample Data
    def step1():
        sys.path.insert(0, f'{project_root}/ingestion/sample-data')
        from generate_sample_data import generate_sales_data, save_data
        df = generate_sales_data(num_records=1000)
        save_data(df, output_dir=f'{project_root}/ingestion/sample-data/data')
        return True
    
    if not run_step("Generate Sample Data", step1):
        sys.exit(1)
    
    # Step 2: Upload to S3
    def step2():
        sys.path.insert(0, f'{project_root}/scripts')
        from upload_to_s3 import upload_sales_data
        return upload_sales_data()
    
    if not run_step("Upload to S3 (Bronze Layer)", step2):
        sys.exit(1)
    
    # Step 3: ETL Processing
    def step3():
        sys.path.insert(0, f'{project_root}/processing')
        from process_sales_data import run_etl_pipeline
        return run_etl_pipeline()
    
    if not run_step("ETL Processing (Silver & Gold Layers)", step3):
        sys.exit(1)
    
    # Step 4: Analytics
    def step4():
        sys.path.insert(0, f'{project_root}/analytics/notebooks')
        from sales_analysis import generate_sales_report, create_visualizations
        generate_sales_report()
        create_visualizations()
        return True
    
    if not run_step("Generate Analytics & Reports", step4):
        sys.exit(1)
    
    # Pipeline Complete
    print_header("PIPELINE EXECUTION COMPLETE")
    print(f"✓ All steps completed successfully")
    print(f"Finished: {datetime.now()}")
    print("\nNext steps:")
    print("  • Check S3 buckets for processed data")
    print("  • Review analytics/outputs/ for visualizations")
    print("  • Query data using Athena or connect BI tools")
    print("=" * 80)

if __name__ == "__main__":
    main()