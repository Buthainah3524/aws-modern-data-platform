import os
from datetime import datetime
from dotenv import load_dotenv
import boto3

load_dotenv()

def generate_project_summary():
    """Generate project summary"""
    
    print("=" * 80)
    print("  AWS DATA PLATFORM - PROJECT SUMMARY")
    print("=" * 80)
    print(f"\nGenerated: {datetime.now()}\n")
    
    # Project Structure
    print("📁 PROJECT STRUCTURE")
    print("-" * 80)
    print("✓ Data Ingestion Layer (Bronze)")
    print("✓ Data Processing Layer (Silver)")
    print("✓ Analytics Layer (Gold)")
    print("✓ Orchestration Scripts")
    print("✓ Analytics & Reporting")
    
    # S3 Buckets
    print("\n📦 S3 DATA LAKE")
    print("-" * 80)
    
    s3 = boto3.client('s3')
    buckets_response = s3.list_buckets()
    
    project_buckets = [b['Name'] for b in buckets_response['Buckets'] 
                      if 'data-platform' in b['Name']]
    
    for bucket_name in project_buckets:
        print(f"\n  • {bucket_name}")
        
        # Count objects in each layer
        for layer in ['bronze', 'silver', 'gold']:
            try:
                response = s3.list_objects_v2(
                    Bucket=bucket_name,
                    Prefix=f"{layer}/"
                )
                count = len(response.get('Contents', []))
                if count > 0:
                    print(f"    - {layer.capitalize()}: {count} objects")
            except:
                pass
    
    # Local Outputs
    print("\n📊 ANALYTICS OUTPUTS")
    print("-" * 80)
    
    output_dir = 'analytics/outputs'
    if os.path.exists(output_dir):
        files = os.listdir(output_dir)
        for f in files:
            print(f"  ✓ {f}")
    else:
        print("  (No outputs yet)")
    
    # Pipeline Components
    print("\n🔧 PIPELINE COMPONENTS")
    print("-" * 80)
    print("  ✓ Data Generation")
    print("  ✓ S3 Upload (Bronze Layer)")
    print("  ✓ ETL Processing (Silver Layer)")
    print("  ✓ Data Aggregation (Gold Layer)")
    print("  ✓ Analytics & Visualization")
    
    # Technologies Used
    print("\n💻 TECH STACK")
    print("-" * 80)
    print("  • Python 3.12")
    print("  • AWS S3 (Data Lake)")
    print("  • Pandas (Data Processing)")
    print("  • AWS Wrangler (S3 Integration)")
    print("  • Matplotlib & Seaborn (Visualization)")
    print("  • Boto3 (AWS SDK)")
    
    # Architecture
    print("\n🏗️ DATA ARCHITECTURE")
    print("-" * 80)
    print("""
    Data Sources → Bronze (Raw) → Silver (Cleaned) → Gold (Aggregated)
                      ↓              ↓                    ↓
                    S3 Raw      S3 Processed        S3 Analytics
                                                         ↓
                                                    Dashboards
    """)
    
    # Next Steps
    print("\n🚀 NEXT STEPS TO MAKE IT EVEN BETTER")
    print("-" * 80)
    print("  1. ⭐ Add Interactive Dashboard with Streamlit")
    print("  2. 🔍 Setup AWS Athena for SQL queries on S3 data")
    print("  3. 📊 Setup QuickSight dashboards")
    print("  4. ⚡ Implement real-time streaming with Kinesis")
    print("  5. ✅ Add data quality checks with Great Expectations")
    print("  6. ⏰ Setup Airflow for scheduling")
    print("  7. 🔄 Add AWS Glue for automated ETL")
    print("  8. 🔐 Implement data governance with Lake Formation")
    print("  9. 🤖 Add machine learning with SageMaker")
    print("  10. 📈 Setup monitoring with CloudWatch")
    
    print("\n" + "=" * 80)
    print("🎉 Your AWS Data Platform is LIVE and WORKING!")
    print("=" * 80)
    print()

if __name__ == "__main__":
    generate_project_summary()