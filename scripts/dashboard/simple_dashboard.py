import pandas as pd
import awswrangler as wr
import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

def load_gold_data(table_name):
    """Load data from S3 gold layer"""
    bucket = os.getenv('S3_BUCKET_PROCESSED')
    path = f"s3://{bucket}/gold/sales/{table_name}/"
    
    try:
        df = wr.s3.read_parquet(path, dataset=True)
        return df
    except Exception as e:
        print(f"Error loading {table_name}: {e}")
        return None

def generate_html_dashboard():
    """Generate HTML dashboard"""
    
    print("Loading data from S3...")
    
    daily_sales = load_gold_data('daily_sales')
    product_perf = load_gold_data('product_performance')
    regional = load_gold_data('regional_analysis')
    customer = load_gold_data('customer_analysis')
    
    # Calculate metrics
    if daily_sales is not None:
        total_revenue = daily_sales['total_revenue'].sum()
        total_orders = daily_sales['total_orders'].sum()
        avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
    else:
        total_revenue = 0
        total_orders = 0
        avg_order_value = 0
    
    # Generate HTML
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Sales Analytics Dashboard</title>
        <meta charset="UTF-8">
        <style>
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: #333;
                padding: 20px;
            }}
            
            .container {{
                max-width: 1400px;
                margin: 0 auto;
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                overflow: hidden;
            }}
            
            .header {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 40px;
                text-align: center;
            }}
            
            .header h1 {{
                font-size: 3rem;
                margin-bottom: 10px;
            }}
            
            .metrics {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 20px;
                padding: 40px;
                background: #f8f9fa;
            }}
            
            .metric-card {{
                background: white;
                padding: 30px;
                border-radius: 15px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                text-align: center;
                transition: transform 0.3s;
            }}
            
            .metric-card:hover {{
                transform: translateY(-5px);
                box-shadow: 0 8px 12px rgba(0,0,0,0.15);
            }}
            
            .metric-icon {{
                font-size: 3rem;
                margin-bottom: 15px;
            }}
            
            .metric-value {{
                font-size: 2.5rem;
                font-weight: bold;
                color: #667eea;
                margin: 10px 0;
            }}
            
            .metric-label {{
                color: #666;
                font-size: 1rem;
            }}
            
            .content {{
                padding: 40px;
            }}
            
            .section {{
                margin-bottom: 40px;
            }}
            
            .section h2 {{
                color: #667eea;
                margin-bottom: 20px;
                font-size: 2rem;
                border-bottom: 3px solid #667eea;
                padding-bottom: 10px;
            }}
            
            table {{
                width: 100%;
                border-collapse: collapse;
                background: white;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                border-radius: 10px;
                overflow: hidden;
            }}
            
            th {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 15px;
                text-align: left;
                font-weight: 600;
            }}
            
            td {{
                padding: 15px;
                border-bottom: 1px solid #eee;
            }}
            
            tr:hover {{
                background: #f8f9fa;
            }}
            
            .footer {{
                background: #2c3e50;
                color: white;
                padding: 30px;
                text-align: center;
            }}
            
            .grid-2 {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
                gap: 30px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🚀 Sales Analytics Dashboard</h1>
                <p>AWS Modern Data Platform</p>
                <p style="opacity: 0.9; margin-top: 10px;">Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
            
            <div class="metrics">
                <div class="metric-card">
                    <div class="metric-icon">💰</div>
                    <div class="metric-value">${total_revenue:,.2f}</div>
                    <div class="metric-label">Total Revenue</div>
                </div>
                
                <div class="metric-card">
                    <div class="metric-icon">🛒</div>
                    <div class="metric-value">{int(total_orders):,}</div>
                    <div class="metric-label">Total Orders</div>
                </div>
                
                <div class="metric-card">
                    <div class="metric-icon">📊</div>
                    <div class="metric-value">${avg_order_value:.2f}</div>
                    <div class="metric-label">Avg Order Value</div>
                </div>
                
                <div class="metric-card">
                    <div class="metric-icon">📅</div>
                    <div class="metric-value">{len(daily_sales) if daily_sales is not None else 0}</div>
                    <div class="metric-label">Days of Data</div>
                </div>
            </div>
            
            <div class="content">
                <div class="grid-2">
    """
    
    # Top Products Section
    if product_perf is not None:
        html += """
                    <div class="section">
                        <h2>🏆 Top 10 Products</h2>
                        <table>
                            <thead>
                                <tr>
                                    <th>Rank</th>
                                    <th>Product</th>
                                    <th>Revenue</th>
                                    <th>Orders</th>
                                </tr>
                            </thead>
                            <tbody>
        """
        
        for idx, row in product_perf.head(10).iterrows():
            html += f"""
                                <tr>
                                    <td><strong>{idx + 1}</strong></td>
                                    <td>{row['product']}</td>
                                    <td>${row['total_revenue']:,.2f}</td>
                                    <td>{int(row['total_orders']):,}</td>
                                </tr>
            """
        
        html += """
                            </tbody>
                        </table>
                    </div>
        """
    
    # Regional Performance Section
    if regional is not None:
        html += """
                    <div class="section">
                        <h2>🌍 Regional Performance</h2>
                        <table>
                            <thead>
                                <tr>
                                    <th>Country</th>
                                    <th>Region</th>
                                    <th>Revenue</th>
                                    <th>Orders</th>
                                </tr>
                            </thead>
                            <tbody>
        """
        
        regional_sorted = regional.sort_values('total_revenue', ascending=False)
        for idx, row in regional_sorted.iterrows():
            html += f"""
                                <tr>
                                    <td>{row['country']}</td>
                                    <td>{row['region']}</td>
                                    <td>${row['total_revenue']:,.2f}</td>
                                    <td>{int(row['total_orders']):,}</td>
                                </tr>
            """
        
        html += """
                            </tbody>
                        </table>
                    </div>
        """
    
    html += """
                </div>
                
                <div class="section" style="margin-top: 40px;">
                    <h2>👥 Customer Insights</h2>
    """
    
    # Customer Analysis
    if customer is not None:
        html += f"""
                    <div class="metrics">
                        <div class="metric-card">
                            <div class="metric-icon">👥</div>
                            <div class="metric-value">{len(customer):,}</div>
                            <div class="metric-label">Total Customers</div>
                        </div>
                        
                        <div class="metric-card">
                            <div class="metric-icon">📦</div>
                            <div class="metric-value">{customer['total_orders'].mean():.1f}</div>
                            <div class="metric-label">Avg Orders/Customer</div>
                        </div>
                        
                        <div class="metric-card">
                            <div class="metric-icon">💵</div>
                            <div class="metric-value">${customer['total_spent'].mean():,.2f}</div>
                            <div class="metric-label">Avg Customer Value</div>
                        </div>
                    </div>
                    
                    <h3 style="margin: 30px 0 15px 0; color: #667eea;">Top 10 Customers</h3>
                    <table>
                        <thead>
                            <tr>
                                <th>Rank</th>
                                <th>Customer ID</th>
                                <th>Total Spent</th>
                                <th>Orders</th>
                            </tr>
                        </thead>
                        <tbody>
        """
        
        top_customers = customer.nlargest(10, 'total_spent')
        for idx, row in top_customers.iterrows():
            html += f"""
                            <tr>
                                <td><strong>{idx + 1}</strong></td>
                                <td>{row['customer_id']}</td>
                                <td>${row['total_spent']:,.2f}</td>
                                <td>{int(row['total_orders']):,}</td>
                            </tr>
            """
        
        html += """
                        </tbody>
                    </table>
        """
    
    html += """
                </div>
            </div>
            
            <div class="footer">
                <p>🚀 AWS Modern Data Platform</p>
                <p style="margin-top: 10px; opacity: 0.8;">Built with Python, AWS S3, Pandas & AWS Wrangler</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return html

if __name__ == "__main__":
    print("Generating HTML Dashboard...")
    
    html_content = generate_html_dashboard()
    
    # Save to file
    output_file = "dashboard/sales_dashboard.html"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    print(f"\n✓ Dashboard generate