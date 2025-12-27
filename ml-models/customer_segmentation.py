import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import joblib
import warnings
warnings.filterwarnings('ignore')

class CustomerSegmentation:
    """K-Means clustering for customer segmentation"""
    
    def __init__(self, n_clusters=4):
        self.n_clusters = n_clusters
        self.model = None
        self.scaler = StandardScaler()
    
    def generate_customer_data(self, num_customers=200):
        """Generate synthetic customer data"""
        
        print("\n" + "=" * 70)
        print("👥 Generating Customer Data")
        print("=" * 70)
        
        np.random.seed(42)
        
        data = {
            'customer_id': [f'CUST-{i:03d}' for i in range(1, num_customers + 1)],
            'total_spent': np.random.lognormal(7, 1, num_customers),
            'num_orders': np.random.poisson(8, num_customers),
            'avg_order_value': np.random.normal(200, 80, num_customers),
            'days_since_last_order': np.random.randint(1, 180, num_customers),
            'total_items_purchased': np.random.randint(1, 50, num_customers),
        }
        
        df = pd.DataFrame(data)
        df['total_spent'] = df['total_spent'].clip(upper=10000)
        df['avg_order_value'] = df['avg_order_value'].clip(lower=50)
        
        print(f"✓ Generated {len(df)} customer profiles")
        print(f"✓ Features: {list(df.columns[1:])}")
        
        return df
    
    def train_model(self, df):
        """Train K-Means clustering model"""
        
        print("\n" + "=" * 70)
        print("🤖 Training Customer Segmentation Model")
        print("=" * 70)
        
        # Prepare features
        features = ['total_spent', 'num_orders', 'avg_order_value', 
                   'days_since_last_order', 'total_items_purchased']
        
        X = df[features]
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train K-Means
        print(f"\nTraining K-Means with {self.n_clusters} clusters...")
        self.model = KMeans(n_clusters=self.n_clusters, random_state=42, n_init=10)
        df['segment'] = self.model.fit_predict(X_scaled)
        
        # Analyze segments
        print("\n" + "=" * 70)
        print("📊 Customer Segments Analysis")
        print("=" * 70)
        
        segment_names = {
            0: "💎 VIP Champions",
            1: "⭐ Loyal Customers", 
            2: "🎯 Potential Loyalists",
            3: "💤 At Risk"
        }
        
        for segment_id in range(self.n_clusters):
            segment_data = df[df['segment'] == segment_id]
            
            print(f"\n{segment_names.get(segment_id, f'Segment {segment_id}')}:")
            print(f"  • Count: {len(segment_data)} customers ({len(segment_data)/len(df)*100:.1f}%)")
            print(f"  • Avg Spent: ${segment_data['total_spent'].mean():,.2f}")
            print(f"  • Avg Orders: {segment_data['num_orders'].mean():.1f}")
            print(f"  • Avg Order Value: ${segment_data['avg_order_value'].mean():.2f}")
            print(f"  • Days Since Last Order: {segment_data['days_since_last_order'].mean():.0f}")
        
        return df
    
    def get_recommendations(self, df):
        """Get marketing recommendations for each segment"""
        
        print("\n" + "=" * 70)
        print("💡 Marketing Recommendations")
        print("=" * 70)
        
        recommendations = {
            0: {
                'name': '💎 VIP Champions',
                'strategy': 'Reward & Retain',
                'actions': [
                    'Exclusive early access to new products',
                    'VIP customer service hotline',
                    'Personalized thank you gifts',
                    'Invite to exclusive events'
                ]
            },
            1: {
                'name': '⭐ Loyal Customers',
                'strategy': 'Upsell & Cross-sell',
                'actions': [
                    'Product bundle recommendations',
                    'Loyalty points program',
                    'Referral incentives',
                    'Premium tier upgrade offers'
                ]
            },
            2: {
                'name': '🎯 Potential Loyalists',
                'strategy': 'Nurture & Engage',
                'actions': [
                    'Targeted email campaigns',
                    'First purchase discount',
                    'Educational content about products',
                    'Free shipping on next order'
                ]
            },
            3: {
                'name': '💤 At Risk',
                'strategy': 'Re-engage & Win Back',
                'actions': [
                    'Win-back email campaign',
                    'Special comeback discount (20%+)',
                    'Survey to understand concerns',
                    'Showcase new products/features'
                ]
            }
        }
        
        for segment_id, rec in recommendations.items():
            segment_count = len(df[df['segment'] == segment_id])
            
            print(f"\n{rec['name']} ({segment_count} customers)")
            print(f"  Strategy: {rec['strategy']}")
            print("  Recommended Actions:")
            for action in rec['actions']:
                print(f"    • {action}")
    
    def predict_segment(self, customer_features):
        """Predict segment for a new customer"""
        
        if self.model is None:
            raise ValueError("Model not trained yet!")
        
        features_df = pd.DataFrame([customer_features])
        features_scaled = self.scaler.transform(features_df)
        segment = self.model.predict(features_scaled)[0]
        
        segment_names = {
            0: "💎 VIP Champions",
            1: "⭐ Loyal Customers",
            2: "🎯 Potential Loyalists",
            3: "💤 At Risk"
        }
        
        return segment, segment_names.get(segment, f"Segment {segment}")
    
    def save_model(self, filename='customer_segmentation.joblib'):
        """Save trained model"""
        
        if self.model is None:
            raise ValueError("No model to save!")
        
        filepath = f'ml-models/{filename}'
        joblib.dump({
            'model': self.model,
            'scaler': self.scaler,
            'n_clusters': self.n_clusters
        }, filepath)
        
        print(f"\n✓ Model saved to: {filepath}")

def main():
    """Main function"""
    
    print("\n" + "=" * 70)
    print("👥 CUSTOMER SEGMENTATION MODEL")
    print("=" * 70)
    
    # Create segmentation model
    segmenter = CustomerSegmentation(n_clusters=4)
    
    # Generate customer data
    df = segmenter.generate_customer_data(num_customers=200)
    
    # Train model
    df = segmenter.train_model(df)
    
    # Get recommendations
    segmenter.get_recommendations(df)
    
    # Save model
    segmenter.save_model()
    
    # Test prediction
    print("\n" + "=" * 70)
    print("🧪 Test Customer Classification")
    print("=" * 70)
    
    test_customers = [
        {
            'total_spent': 5000,
            'num_orders': 25,
            'avg_order_value': 200,
            'days_since_last_order': 10,
            'total_items_purchased': 40
        },
        {
            'total_spent': 500,
            'num_orders': 2,
            'avg_order_value': 250,
            'days_since_last_order': 150,
            'total_items_purchased': 3
        }
    ]
    
    for i, customer in enumerate(test_customers, 1):
        segment_id, segment_name = segmenter.predict_segment(customer)
        
        print(f"\nCustomer {i}:")
        print(f"  • Total Spent: ${customer['total_spent']:,}")
        print(f"  • Number of Orders: {customer['num_orders']}")
        print(f"  • Days Since Last Order: {customer['days_since_last_order']}")
        print(f"  → Classified as: {segment_name}")
    
    print("\n" + "=" * 70)
    print("✓ Customer Segmentation Complete!")
    print("=" * 70)

if __name__ == "__main__":
    main()