import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
import joblib
import os
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class SalesPredictor:
    """ML Model for Sales Prediction"""
    
    def __init__(self):
        self.model = None
        self.feature_columns = None
    
    def generate_training_data(self, num_samples=1000):
        """Generate synthetic training data"""
        
        print("\n" + "=" * 70)
        print("📊 Generating Training Data")
        print("=" * 70)
        
        np.random.seed(42)
        
        # Generate features
        data = {
            'day_of_week': np.random.randint(0, 7, num_samples),
            'month': np.random.randint(1, 13, num_samples),
            'day_of_month': np.random.randint(1, 29, num_samples),
            'hour': np.random.randint(0, 24, num_samples),
            'product_price': np.random.uniform(10, 1000, num_samples),
            'discount_percent': np.random.choice([0, 5, 10, 15, 20, 25], num_samples),
            'is_weekend': np.random.randint(0, 2, num_samples),
            'season': np.random.randint(1, 5, num_samples),  # 1=Winter, 2=Spring, 3=Summer, 4=Fall
        }
        
        df = pd.DataFrame(data)
        
        # Generate target variable (sales) based on features
        df['sales'] = (
            100 +  # Base sales
            df['product_price'] * 0.5 +  # Price impact
            df['discount_percent'] * 10 +  # Discount impact
            (df['is_weekend'] * 200) +  # Weekend boost
            (df['hour'].apply(lambda x: 100 if 9 <= x <= 20 else 0)) +  # Peak hours
            (df['season'] * 50) +  # Seasonal impact
            np.random.normal(0, 50, num_samples)  # Random noise
        )
        
        df['sales'] = df['sales'].clip(lower=0)  # No negative sales
        
        print(f"✓ Generated {len(df)} training samples")
        print(f"✓ Features: {list(df.columns[:-1])}")
        print(f"✓ Target: sales (range: ${df['sales'].min():.0f} - ${df['sales'].max():.0f})")
        
        return df
    
    def train_model(self, df):
        """Train the prediction model"""
        
        print("\n" + "=" * 70)
        print("🤖 Training ML Model")
        print("=" * 70)
        
        # Prepare features and target
        X = df.drop('sales', axis=1)
        y = df['sales']
        
        self.feature_columns = X.columns.tolist()
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        print(f"\nTraining set: {len(X_train)} samples")
        print(f"Test set: {len(X_test)} samples")
        
        # Train Random Forest model
        print("\nTraining Random Forest Regressor...")
        self.model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        
        self.model.fit(X_train, y_train)
        
        # Evaluate
        train_pred = self.model.predict(X_train)
        test_pred = self.model.predict(X_test)
        
        train_mae = mean_absolute_error(y_train, train_pred)
        test_mae = mean_absolute_error(y_test, test_pred)
        train_r2 = r2_score(y_train, train_pred)
        test_r2 = r2_score(y_test, test_pred)
        
        print("\n" + "=" * 70)
        print("📊 Model Performance")
        print("=" * 70)
        print(f"\nTraining Set:")
        print(f"  • MAE: ${train_mae:.2f}")
        print(f"  • R² Score: {train_r2:.4f}")
        
        print(f"\nTest Set:")
        print(f"  • MAE: ${test_mae:.2f}")
        print(f"  • R² Score: {test_r2:.4f}")
        
        # Feature importance
        importance = pd.DataFrame({
            'feature': self.feature_columns,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        print(f"\n🔍 Feature Importance:")
        for _, row in importance.iterrows():
            print(f"  • {row['feature']}: {row['importance']:.4f}")
        
        return test_mae, test_r2
    
    def predict(self, features_dict):
        """Make prediction for new data"""
        
        if self.model is None:
            raise ValueError("Model not trained yet!")
        
        # Convert to DataFrame
        df = pd.DataFrame([features_dict])
        
        # Ensure all features are present
        for col in self.feature_columns:
            if col not in df.columns:
                df[col] = 0
        
        df = df[self.feature_columns]
        
        # Predict
        prediction = self.model.predict(df)[0]
        
        return prediction
    
    def predict_next_week(self):
        """Predict sales for the next 7 days"""
        
        print("\n" + "=" * 70)
        print("🔮 7-Day Sales Forecast")
        print("=" * 70)
        
        predictions = []
        today = datetime.now()
        
        for day in range(7):
            future_date = today + timedelta(days=day)
            
            # Create features for that day
            features = {
                'day_of_week': future_date.weekday(),
                'month': future_date.month,
                'day_of_month': future_date.day,
                'hour': 14,  # Assume 2 PM
                'product_price': 500,  # Average price
                'discount_percent': 10,  # Average discount
                'is_weekend': 1 if future_date.weekday() >= 5 else 0,
                'season': (future_date.month % 12 + 3) // 3,
            }
            
            pred = self.predict(features)
            
            predictions.append({
                'date': future_date.strftime('%Y-%m-%d'),
                'day': future_date.strftime('%A'),
                'predicted_sales': pred
            })
            
            day_type = "🎉 Weekend" if features['is_weekend'] else "📅 Weekday"
            print(f"\n{future_date.strftime('%Y-%m-%d')} ({future_date.strftime('%A')})")
            print(f"  {day_type}")
            print(f"  💰 Predicted Sales: ${pred:,.2f}")
        
        total_forecast = sum(p['predicted_sales'] for p in predictions)
        
        print("\n" + "=" * 70)
        print(f"📊 Weekly Forecast: ${total_forecast:,.2f}")
        print(f"📈 Daily Average: ${total_forecast/7:,.2f}")
        print("=" * 70)
        
        return predictions
    
    def save_model(self, filename='sales_predictor.joblib'):
        """Save trained model"""
        
        if self.model is None:
            raise ValueError("No model to save!")
        
        filepath = f'ml-models/{filename}'
        joblib.dump({
            'model': self.model,
            'features': self.feature_columns
        }, filepath)
        
        print(f"\n✓ Model saved to: {filepath}")
    
    def load_model(self, filename='sales_predictor.joblib'):
        """Load saved model"""
        
        filepath = f'ml-models/{filename}'
        
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model file not found: {filepath}")
        
        data = joblib.load(filepath)
        self.model = data['model']
        self.feature_columns = data['features']
        
        print(f"✓ Model loaded from: {filepath}")

def main():
    """Main function"""
    
    print("\n" + "=" * 70)
    print("🤖 SALES PREDICTION ML MODEL")
    print("=" * 70)
    
    # Create predictor
    predictor = SalesPredictor()
    
    # Generate training data
    df = predictor.generate_training_data(num_samples=2000)
    
    # Train model
    mae, r2 = predictor.train_model(df)
    
    # Make predictions
    predictor.predict_next_week()
    
    # Save model
    predictor.save_model()
    
    # Test single prediction
    print("\n" + "=" * 70)
    print("🧪 Test Prediction")
    print("=" * 70)
    
    test_features = {
        'day_of_week': 5,  # Saturday
        'month': 12,
        'day_of_month': 28,
        'hour': 14,
        'product_price': 800,
        'discount_percent': 20,
        'is_weekend': 1,
        'season': 1,
    }
    
    prediction = predictor.predict(test_features)
    
    print("\nTest Scenario:")
    print("  • Day: Saturday (Weekend)")
    print("  • Time: 2:00 PM")
    print("  • Product Price: $800")
    print("  • Discount: 20%")
    print(f"\n💰 Predicted Sales: ${prediction:,.2f}")
    
    print("\n" + "=" * 70)
    print("✓ ML Model Training Complete!")
    print("=" * 70)

if __name__ == "__main__":
    main()