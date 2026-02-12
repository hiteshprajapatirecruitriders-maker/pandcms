"""
Fraud Detection ML Model for Insurance Claims
Data Scientist Implementation
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, roc_curve
import joblib
import mysql.connector
from datetime import datetime
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

class FraudDetectionModel:
    """
    ML Model for detecting fraudulent insurance claims
    """
    
    def __init__(self, db_config):
        self.db_config = db_config
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_importance = None
        
    def load_data_from_db(self):
        """Load claims data from MySQL database"""
        connection = mysql.connector.connect(**self.db_config)
        
        query = """
        SELECT 
            c.claim_id,
            c.claim_amount,
            c.fraud_flag,
            c.claim_type,
            c.incident_date,
            c.filed_date,
            c.priority,
            p.policy_type,
            p.premium_amount,
            p.coverage_amount,
            p.deductible,
            p.risk_score,
            cust.customer_type,
            cust.credit_score,
            cust.risk_category,
            DATEDIFF(c.filed_date, c.incident_date) as days_to_report,
            YEAR(c.incident_date) as incident_year,
            MONTH(c.incident_date) as incident_month,
            DAYOFWEEK(c.incident_date) as incident_day_of_week
        FROM claims c
        JOIN policies p ON c.policy_id = p.policy_id
        JOIN customers cust ON c.customer_id = cust.customer_id
        WHERE c.claim_amount > 0
        """
        
        df = pd.read_sql(query, connection)
        connection.close()
        
        print(f"Loaded {len(df)} claims from database")
        return df
    
    def engineer_features(self, df):
        """Feature engineering for fraud detection"""
        
        # Claim to premium ratio
        df['claim_to_premium_ratio'] = df['claim_amount'] / (df['premium_amount'] + 1)
        
        # Claim to coverage ratio
        df['claim_to_coverage_ratio'] = df['claim_amount'] / (df['coverage_amount'] + 1)
        
        # High claim amount flag
        df['high_claim_amount'] = (df['claim_amount'] > df['claim_amount'].quantile(0.75)).astype(int)
        
        # Quick reporting (same day)
        df['quick_report'] = (df['days_to_report'] == 0).astype(int)
        
        # Weekend incident
        df['weekend_incident'] = (df['incident_day_of_week'].isin([1, 7])).astype(int)
        
        # High risk customer
        df['high_risk_customer'] = (df['risk_category'] == 'High').astype(int)
        
        # Low credit score
        df['low_credit_score'] = (df['credit_score'] < 650).astype(int)
        
        # Seasonal patterns
        df['is_winter'] = df['incident_month'].isin([12, 1, 2]).astype(int)
        df['is_summer'] = df['incident_month'].isin([6, 7, 8]).astype(int)
        
        # Encode categorical variables
        categorical_features = ['claim_type', 'policy_type', 'customer_type', 'priority']
        
        for feature in categorical_features:
            if feature not in self.label_encoders:
                self.label_encoders[feature] = LabelEncoder()
                df[feature + '_encoded'] = self.label_encoders[feature].fit_transform(df[feature])
            else:
                df[feature + '_encoded'] = self.label_encoders[feature].transform(df[feature])
        
        return df
    
    def prepare_training_data(self, df):
        """Prepare features and target for training"""
        
        feature_columns = [
            'claim_amount', 'premium_amount', 'coverage_amount', 'deductible',
            'risk_score', 'credit_score', 'days_to_report',
            'claim_to_premium_ratio', 'claim_to_coverage_ratio',
            'high_claim_amount', 'quick_report', 'weekend_incident',
            'high_risk_customer', 'low_credit_score', 'is_winter', 'is_summer',
            'claim_type_encoded', 'policy_type_encoded', 
            'customer_type_encoded', 'priority_encoded'
        ]
        
        X = df[feature_columns]
        y = df['fraud_flag'].astype(int)
        
        # Handle missing values
        X = X.fillna(X.mean())
        
        return X, y, feature_columns
    
    def train_model(self):
        """Train fraud detection model"""
        
        # Load and prepare data
        df = self.load_data_from_db()
        df = self.engineer_features(df)
        X, y, feature_columns = self.prepare_training_data(df)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model with class weights to handle imbalanced data
        print("\nTraining Random Forest Classifier...")
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            min_samples_split=10,
            min_samples_leaf=5,
            class_weight='balanced',
            random_state=42,
            n_jobs=-1
        )
        
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate model
        y_pred = self.model.predict(X_test_scaled)
        y_pred_proba = self.model.predict_proba(X_test_scaled)[:, 1]
        
        print("\n=== Model Performance ===")
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred, target_names=['Legitimate', 'Fraud']))
        
        print("\nConfusion Matrix:")
        cm = confusion_matrix(y_test, y_pred)
        print(cm)
        
        print(f"\nROC-AUC Score: {roc_auc_score(y_test, y_pred_proba):.4f}")
        
        # Feature importance
        self.feature_importance = pd.DataFrame({
            'feature': feature_columns,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        print("\nTop 10 Important Features:")
        print(self.feature_importance.head(10))
        
        # Cross-validation score
        cv_scores = cross_val_score(self.model, X_train_scaled, y_train, cv=5, scoring='roc_auc')
        print(f"\nCross-Validation ROC-AUC: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
        
        # Save visualizations
        self.plot_feature_importance()
        self.plot_roc_curve(y_test, y_pred_proba)
        self.plot_confusion_matrix(y_test, y_pred)
        
        return {
            'accuracy': (y_pred == y_test).mean(),
            'roc_auc': roc_auc_score(y_test, y_pred_proba),
            'cv_score': cv_scores.mean()
        }
    
    def predict_fraud_probability(self, claim_data):
        """
        Predict fraud probability for a new claim
        Args:
            claim_data: dict with claim features
        Returns:
            dict with fraud_probability, risk_level, and indicators
        """
        
        # Create DataFrame from claim data
        df = pd.DataFrame([claim_data])
        
        # Engineer features
        df = self.engineer_features(df)
        
        # Get feature columns in correct order
        feature_columns = [
            'claim_amount', 'premium_amount', 'coverage_amount', 'deductible',
            'risk_score', 'credit_score', 'days_to_report',
            'claim_to_premium_ratio', 'claim_to_coverage_ratio',
            'high_claim_amount', 'quick_report', 'weekend_incident',
            'high_risk_customer', 'low_credit_score', 'is_winter', 'is_summer',
            'claim_type_encoded', 'policy_type_encoded', 
            'customer_type_encoded', 'priority_encoded'
        ]
        
        X = df[feature_columns].fillna(0)
        X_scaled = self.scaler.transform(X)
        
        # Predict
        fraud_probability = self.model.predict_proba(X_scaled)[0][1]
        
        # Determine risk level
        if fraud_probability >= 0.75:
            risk_level = 'Critical'
        elif fraud_probability >= 0.50:
            risk_level = 'High'
        elif fraud_probability >= 0.25:
            risk_level = 'Medium'
        else:
            risk_level = 'Low'
        
        # Identify fraud indicators
        indicators = []
        if df['high_claim_amount'].iloc[0]:
            indicators.append('High claim amount')
        if df['weekend_incident'].iloc[0]:
            indicators.append('Weekend incident')
        if df['quick_report'].iloc[0]:
            indicators.append('Reported same day')
        if df['high_risk_customer'].iloc[0]:
            indicators.append('High-risk customer')
        if df['low_credit_score'].iloc[0]:
            indicators.append('Low credit score')
        if df['claim_to_premium_ratio'].iloc[0] > 5:
            indicators.append('High claim-to-premium ratio')
        
        return {
            'fraud_probability': round(fraud_probability, 4),
            'fraud_score': round(fraud_probability * 10, 2),
            'risk_level': risk_level,
            'indicators': indicators,
            'model_version': 'v1.0'
        }
    
    def plot_feature_importance(self):
        """Plot feature importance"""
        plt.figure(figsize=(10, 6))
        top_features = self.feature_importance.head(15)
        plt.barh(top_features['feature'], top_features['importance'])
        plt.xlabel('Importance')
        plt.title('Top 15 Features for Fraud Detection')
        plt.tight_layout()
        plt.savefig('/home/claude/feature_importance.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("Saved feature importance plot")
    
    def plot_roc_curve(self, y_true, y_pred_proba):
        """Plot ROC curve"""
        fpr, tpr, _ = roc_curve(y_true, y_pred_proba)
        roc_auc = roc_auc_score(y_true, y_pred_proba)
        
        plt.figure(figsize=(8, 6))
        plt.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (AUC = {roc_auc:.2f})')
        plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', label='Random')
        plt.xlim([0.0, 1.0])
        plt.ylim([0.0, 1.05])
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.title('Receiver Operating Characteristic (ROC) Curve')
        plt.legend(loc="lower right")
        plt.grid(alpha=0.3)
        plt.savefig('/home/claude/roc_curve.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("Saved ROC curve plot")
    
    def plot_confusion_matrix(self, y_true, y_pred):
        """Plot confusion matrix"""
        cm = confusion_matrix(y_true, y_pred)
        
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                    xticklabels=['Legitimate', 'Fraud'],
                    yticklabels=['Legitimate', 'Fraud'])
        plt.ylabel('Actual')
        plt.xlabel('Predicted')
        plt.title('Confusion Matrix - Fraud Detection')
        plt.savefig('/home/claude/confusion_matrix.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("Saved confusion matrix plot")
    
    def save_model(self, filepath='/home/claude/fraud_detection_model.pkl'):
        """Save trained model"""
        model_package = {
            'model': self.model,
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'feature_importance': self.feature_importance,
            'version': 'v1.0',
            'trained_date': datetime.now().isoformat()
        }
        joblib.dump(model_package, filepath)
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath='/home/claude/fraud_detection_model.pkl'):
        """Load trained model"""
        model_package = joblib.load(filepath)
        self.model = model_package['model']
        self.scaler = model_package['scaler']
        self.label_encoders = model_package['label_encoders']
        self.feature_importance = model_package['feature_importance']
        print(f"Model loaded from {filepath}")

# Analytics Functions for Data Scientist

def calculate_loss_ratio_by_policy_type(db_config):
    """Calculate loss ratio segmented by policy type"""
    connection = mysql.connector.connect(**db_config)
    
    query = """
    SELECT 
        p.policy_type,
        COUNT(DISTINCT p.policy_id) as policy_count,
        SUM(p.premium_amount) as total_premium,
        COUNT(c.claim_id) as claim_count,
        SUM(c.settled_amount) as total_claims_paid,
        (SUM(c.settled_amount) / SUM(p.premium_amount) * 100) as loss_ratio
    FROM policies p
    LEFT JOIN claims c ON p.policy_id = c.policy_id AND c.status = 'Settled'
    WHERE p.status = 'Active'
    GROUP BY p.policy_type
    ORDER BY loss_ratio DESC
    """
    
    df = pd.read_sql(query, connection)
    connection.close()
    
    return df

def customer_lifetime_value_analysis(db_config):
    """Calculate customer lifetime value"""
    connection = mysql.connector.connect(**db_config)
    
    query = """
    SELECT 
        c.customer_id,
        c.first_name,
        c.last_name,
        c.customer_type,
        c.credit_score,
        COUNT(DISTINCT p.policy_id) as num_policies,
        SUM(p.premium_amount) as total_premium_paid,
        COUNT(cl.claim_id) as num_claims,
        SUM(cl.claim_amount) as total_claims,
        (SUM(p.premium_amount) - COALESCE(SUM(cl.settled_amount), 0)) as net_value
    FROM customers c
    LEFT JOIN policies p ON c.customer_id = p.customer_id
    LEFT JOIN claims cl ON c.customer_id = cl.customer_id
    WHERE c.is_active = TRUE
    GROUP BY c.customer_id
    HAVING num_policies > 0
    ORDER BY net_value DESC
    LIMIT 100
    """
    
    df = pd.read_sql(query, connection)
    connection.close()
    
    return df

def actuarial_triangle_analysis(db_config):
    """Create loss development triangle for reserving"""
    connection = mysql.connector.connect(**db_config)
    
    query = """
    SELECT 
        YEAR(incident_date) as accident_year,
        YEAR(filed_date) as development_year,
        COUNT(*) as claim_count,
        SUM(claim_amount) as incurred_losses,
        SUM(settled_amount) as paid_losses
    FROM claims
    WHERE incident_date >= DATE_SUB(CURDATE(), INTERVAL 5 YEAR)
    GROUP BY accident_year, development_year
    ORDER BY accident_year, development_year
    """
    
    df = pd.read_sql(query, connection)
    connection.close()
    
    # Pivot to create triangle
    triangle = df.pivot_table(
        index='accident_year',
        columns='development_year',
        values='paid_losses',
        aggfunc='sum'
    )
    
    return triangle

# Main execution
if __name__ == "__main__":
    
    DB_CONFIG = {
        'host': 'localhost',
        'database': 'insurance_db',
        'user': 'root',
        'password': 'your_password'
    }
    
    print("=== Fraud Detection ML Model Training ===\n")
    
    # Initialize and train model
    fraud_model = FraudDetectionModel(DB_CONFIG)
    metrics = fraud_model.train_model()
    
    # Save model
    fraud_model.save_model()
    
    print("\n=== Testing Prediction ===")
    
    # Test prediction
    test_claim = {
        'claim_amount': 25000,
        'premium_amount': 1500,
        'coverage_amount': 200000,
        'deductible': 1000,
        'risk_score': 7.5,
        'credit_score': 620,
        'days_to_report': 0,
        'claim_type': 'Auto Accident',
        'policy_type': 'Auto',
        'customer_type': 'Individual',
        'priority': 'High',
        'incident_date': '2024-01-15',
        'filed_date': '2024-01-15',
        'incident_day_of_week': 7,  # Sunday
        'incident_month': 1,
        'incident_year': 2024,
        'risk_category': 'High'
    }
    
    prediction = fraud_model.predict_fraud_probability(test_claim)
    print(f"\nFraud Prediction:")
    print(f"  Probability: {prediction['fraud_probability']}")
    print(f"  Risk Level: {prediction['risk_level']}")
    print(f"  Indicators: {prediction['indicators']}")
    
    print("\n=== Additional Analytics ===")
    
    # Loss ratio analysis
    print("\nLoss Ratio by Policy Type:")
    loss_ratio_df = calculate_loss_ratio_by_policy_type(DB_CONFIG)
    print(loss_ratio_df)
    
    print("\n=== Model Training Complete ===")
