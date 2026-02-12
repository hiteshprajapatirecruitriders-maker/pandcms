"""
Flask API for P&C Insurance System
Includes integrations with:
- Credit Check API (Experian simulation)
- Vehicle Data API (CARFAX simulation)
- OCR Service (AWS Textract simulation)
- Payment Gateway (Stripe simulation)
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
import requests
import json
from datetime import datetime, timedelta
import base64
import hashlib
import random

app = Flask(__name__)
CORS(app)

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'database': 'insurance_db',
    'user': 'root',
    'password': 'your_password'
}

def get_db_connection():
    """Create database connection"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        print(f"Database connection error: {e}")
        return None

# ==============================================
# THIRD-PARTY API INTEGRATIONS
# ==============================================

class CreditCheckAPI:
    """
    Simulates Experian/TransUnion Credit Check API
    In production, replace with actual API credentials
    """
    BASE_URL = "https://api.experian.com/consumerservices/credit"
    API_KEY = "YOUR_EXPERIAN_API_KEY"
    
    @staticmethod
    def check_credit_score(customer_data):
        """
        Check customer credit score
        Args:
            customer_data: dict with first_name, last_name, ssn, dob, address
        Returns:
            dict with credit_score, credit_tier, factors
        """
        # Simulation - In production, call real API
        simulated_response = {
            'credit_score': random.randint(550, 850),
            'credit_tier': random.choice(['Excellent', 'Good', 'Fair', 'Poor']),
            'payment_history': random.randint(70, 100),
            'credit_utilization': random.randint(10, 80),
            'derogatory_marks': random.randint(0, 3),
            'factors': []
        }
        
        if simulated_response['credit_score'] >= 750:
            simulated_response['credit_tier'] = 'Excellent'
        elif simulated_response['credit_score'] >= 700:
            simulated_response['credit_tier'] = 'Good'
        elif simulated_response['credit_score'] >= 650:
            simulated_response['credit_tier'] = 'Fair'
        else:
            simulated_response['credit_tier'] = 'Poor'
        
        # Log API call
        log_api_call('Experian Credit Check', '/credit/score', 
                     customer_data, simulated_response, 200, True)
        
        return simulated_response

class VehicleDataAPI:
    """
    Simulates CARFAX/NMVTIS Vehicle History API
    """
    BASE_URL = "https://api.carfax.com/vehicle"
    API_KEY = "YOUR_CARFAX_API_KEY"
    
    @staticmethod
    def get_vehicle_history(vin):
        """
        Get vehicle history report
        Args:
            vin: Vehicle Identification Number
        Returns:
            dict with vehicle details, accident history, ownership
        """
        # Simulation
        simulated_response = {
            'vin': vin,
            'year': random.randint(2015, 2024),
            'make': random.choice(['Toyota', 'Honda', 'Ford', 'Chevrolet']),
            'model': 'Camry',
            'mileage': random.randint(10000, 150000),
            'accident_count': random.randint(0, 3),
            'owner_count': random.randint(1, 4),
            'title_status': random.choice(['Clean', 'Salvage', 'Rebuilt']),
            'estimated_value': random.randint(15000, 45000),
            'theft_record': False,
            'service_records': random.randint(5, 25)
        }
        
        log_api_call('CARFAX Vehicle API', f'/vehicle/{vin}', 
                     {'vin': vin}, simulated_response, 200, True)
        
        return simulated_response

class OCRService:
    """
    Simulates AWS Textract OCR Service
    """
    @staticmethod
    def extract_text_from_image(image_data):
        """
        Extract text from accident photos, documents
        Args:
            image_data: base64 encoded image
        Returns:
            dict with extracted_text, confidence, key_values
        """
        # Simulation - In production, use AWS Textract
        simulated_extraction = {
            'extracted_text': 'Accident Report\nDate: 2024-01-15\nLocation: Highway 101\nDamage: Front bumper, hood\nEstimated Repair Cost: $3,500',
            'confidence_score': round(random.uniform(0.85, 0.99), 2),
            'key_values': {
                'document_type': 'Accident Report',
                'date': '2024-01-15',
                'location': 'Highway 101',
                'damage_description': 'Front bumper, hood',
                'estimated_cost': '$3,500'
            },
            'detected_entities': ['Date', 'Location', 'Cost', 'Vehicle Parts']
        }
        
        log_api_call('AWS Textract', '/ocr/extract', 
                     {'image_size': len(image_data)}, simulated_extraction, 200, True)
        
        return simulated_extraction

class PaymentGatewayAPI:
    """
    Simulates Stripe Payment Gateway
    """
    BASE_URL = "https://api.stripe.com/v1"
    API_KEY = "YOUR_STRIPE_SECRET_KEY"
    
    @staticmethod
    def process_payment(payment_data):
        """
        Process payment transaction
        Args:
            payment_data: dict with amount, payment_method, customer_id
        Returns:
            dict with transaction_id, status, receipt_url
        """
        # Simulation
        success = random.random() > 0.05  # 95% success rate
        
        simulated_response = {
            'transaction_id': f"ch_{hashlib.md5(str(random.random()).encode()).hexdigest()[:24]}",
            'status': 'succeeded' if success else 'failed',
            'amount': payment_data.get('amount'),
            'currency': 'usd',
            'payment_method': payment_data.get('payment_method'),
            'receipt_url': f"https://stripe.com/receipts/{'x' * 20}",
            'created': datetime.now().isoformat()
        }
        
        log_api_call('Stripe Payment', '/charges', 
                     payment_data, simulated_response, 200, success)
        
        return simulated_response

def log_api_call(api_name, endpoint, request_data, response_data, status_code, success):
    """Log API integration calls to database"""
    try:
        connection = get_db_connection()
        if connection:
            cursor = connection.cursor()
            query = """
            INSERT INTO api_integration_log 
            (api_name, endpoint, request_type, request_payload, response_payload, 
             status_code, response_time_ms, success)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                api_name, endpoint, 'POST', 
                json.dumps(request_data), json.dumps(response_data),
                status_code, random.randint(100, 500), success
            ))
            connection.commit()
            cursor.close()
            connection.close()
    except Exception as e:
        print(f"Error logging API call: {e}")

# ==============================================
# CORE API ENDPOINTS
# ==============================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'P&C Insurance API'
    }), 200

@app.route('/api/customers', methods=['GET', 'POST'])
def customers():
    """Get all customers or create new customer"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = connection.cursor(dictionary=True)
    
    if request.method == 'GET':
        # Get query parameters for filtering
        customer_type = request.args.get('type')
        risk_category = request.args.get('risk')
        
        query = "SELECT * FROM customers WHERE is_active = TRUE"
        params = []
        
        if customer_type:
            query += " AND customer_type = %s"
            params.append(customer_type)
        if risk_category:
            query += " AND risk_category = %s"
            params.append(risk_category)
        
        query += " LIMIT 100"
        cursor.execute(query, params)
        customers = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return jsonify({
            'count': len(customers),
            'customers': customers
        }), 200
    
    elif request.method == 'POST':
        data = request.json
        
        # Validate required fields
        required_fields = ['first_name', 'last_name', 'email', 'phone']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        query = """
        INSERT INTO customers 
        (first_name, last_name, email, phone, date_of_birth, address_line1, 
         city, state, zip_code, customer_type, credit_score)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        try:
            cursor.execute(query, (
                data['first_name'], data['last_name'], data['email'], data['phone'],
                data.get('date_of_birth'), data.get('address_line1'),
                data.get('city'), data.get('state'), data.get('zip_code'),
                data.get('customer_type', 'Individual'), data.get('credit_score', 700)
            ))
            connection.commit()
            customer_id = cursor.lastrowid
            
            cursor.close()
            connection.close()
            
            return jsonify({
                'message': 'Customer created successfully',
                'customer_id': customer_id
            }), 201
        except Error as e:
            return jsonify({'error': str(e)}), 400

@app.route('/api/customers/<int:customer_id>/credit-check', methods=['POST'])
def credit_check(customer_id):
    """Perform credit check for customer"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM customers WHERE customer_id = %s", (customer_id,))
    customer = cursor.fetchone()
    
    if not customer:
        cursor.close()
        connection.close()
        return jsonify({'error': 'Customer not found'}), 404
    
    # Call credit check API
    credit_data = CreditCheckAPI.check_credit_score({
        'first_name': customer['first_name'],
        'last_name': customer['last_name'],
        'dob': str(customer['date_of_birth']),
        'address': customer['address_line1']
    })
    
    # Update customer record
    cursor.execute(
        "UPDATE customers SET credit_score = %s WHERE customer_id = %s",
        (credit_data['credit_score'], customer_id)
    )
    connection.commit()
    
    cursor.close()
    connection.close()
    
    return jsonify({
        'customer_id': customer_id,
        'credit_check': credit_data
    }), 200

@app.route('/api/quotes', methods=['POST'])
def create_quote():
    """Create insurance quote with rating calculation"""
    data = request.json
    
    # Validate required fields
    required_fields = ['customer_id', 'policy_type', 'coverage_amount']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400
    
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = connection.cursor(dictionary=True)
    
    # Get customer information for rating
    cursor.execute(
        "SELECT * FROM customers WHERE customer_id = %s",
        (data['customer_id'],)
    )
    customer = cursor.fetchone()
    
    if not customer:
        return jsonify({'error': 'Customer not found'}), 404
    
    # Rating algorithm (simplified)
    base_premium = {
        'Auto': 1200,
        'Home': 1500,
        'Renters': 400,
        'Commercial Property': 8000,
        'Business Liability': 5000
    }
    
    premium = base_premium.get(data['policy_type'], 1000)
    
    # Adjust for risk factors
    credit_score = customer.get('credit_score', 700)
    if credit_score < 650:
        premium *= 1.3
    elif credit_score > 750:
        premium *= 0.9
    
    # Coverage adjustment
    coverage_amount = data['coverage_amount']
    if coverage_amount > 500000:
        premium *= 1.2
    
    # Generate quote
    import random
    quote_number = f"QTE-{random.randint(100000, 999999)}"
    valid_until = (datetime.now() + timedelta(days=30)).date()
    
    query = """
    INSERT INTO quotes 
    (quote_number, customer_id, agent_id, policy_type, coverage_amount, 
     deductible, quoted_premium, quote_status, valid_until)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    
    cursor.execute(query, (
        quote_number, data['customer_id'], data.get('agent_id'),
        data['policy_type'], coverage_amount, data.get('deductible', 1000),
        round(premium, 2), 'Sent', valid_until
    ))
    connection.commit()
    quote_id = cursor.lastrowid
    
    cursor.close()
    connection.close()
    
    return jsonify({
        'quote_id': quote_id,
        'quote_number': quote_number,
        'quoted_premium': round(premium, 2),
        'coverage_amount': coverage_amount,
        'valid_until': str(valid_until)
    }), 201

@app.route('/api/policies', methods=['GET', 'POST'])
def policies():
    """Get policies or create new policy"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = connection.cursor(dictionary=True)
    
    if request.method == 'GET':
        status = request.args.get('status')
        policy_type = request.args.get('type')
        
        query = "SELECT * FROM policies WHERE 1=1"
        params = []
        
        if status:
            query += " AND status = %s"
            params.append(status)
        if policy_type:
            query += " AND policy_type = %s"
            params.append(policy_type)
        
        query += " LIMIT 100"
        cursor.execute(query, params)
        policies = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return jsonify({
            'count': len(policies),
            'policies': policies
        }), 200

@app.route('/api/claims', methods=['GET', 'POST'])
def claims():
    """Get claims or file new claim"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = connection.cursor(dictionary=True)
    
    if request.method == 'GET':
        status = request.args.get('status')
        fraud_flagged = request.args.get('fraud')
        
        query = "SELECT * FROM claims WHERE 1=1"
        params = []
        
        if status:
            query += " AND status = %s"
            params.append(status)
        if fraud_flagged:
            query += " AND fraud_flag = %s"
            params.append(fraud_flagged == 'true')
        
        query += " ORDER BY filed_date DESC LIMIT 100"
        cursor.execute(query, params)
        claims = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return jsonify({
            'count': len(claims),
            'claims': claims
        }), 200
    
    elif request.method == 'POST':
        data = request.json
        
        # Validate required fields
        required_fields = ['policy_id', 'claim_type', 'incident_date', 'claim_amount']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Get policy and customer info
        cursor.execute(
            "SELECT customer_id FROM policies WHERE policy_id = %s",
            (data['policy_id'],)
        )
        policy = cursor.fetchone()
        
        if not policy:
            return jsonify({'error': 'Policy not found'}), 404
        
        # Generate claim number
        import random
        claim_number = f"CLM-{random.randint(100000, 999999)}"
        
        # Calculate fraud score (simplified ML model simulation)
        fraud_score = calculate_fraud_score(data)
        fraud_flag = fraud_score > 7.5
        
        query = """
        INSERT INTO claims 
        (claim_number, policy_id, customer_id, claim_type, incident_date, 
         claim_amount, status, fraud_score, fraud_flag, description)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        cursor.execute(query, (
            claim_number, data['policy_id'], policy['customer_id'],
            data['claim_type'], data['incident_date'], data['claim_amount'],
            'Filed', fraud_score, fraud_flag, data.get('description', '')
        ))
        connection.commit()
        claim_id = cursor.lastrowid
        
        cursor.close()
        connection.close()
        
        return jsonify({
            'claim_id': claim_id,
            'claim_number': claim_number,
            'fraud_score': fraud_score,
            'fraud_flag': fraud_flag,
            'status': 'Filed'
        }), 201

@app.route('/api/claims/<int:claim_id>/ocr', methods=['POST'])
def process_claim_document(claim_id):
    """Process claim document with OCR"""
    if 'document' not in request.files:
        return jsonify({'error': 'No document provided'}), 400
    
    file = request.files['document']
    image_data = base64.b64encode(file.read()).decode('utf-8')
    
    # Process with OCR
    ocr_result = OCRService.extract_text_from_image(image_data)
    
    # Save to database
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor()
        query = """
        INSERT INTO claim_documents 
        (claim_id, document_type, file_path, ocr_processed, 
         ocr_extracted_text, ocr_confidence_score)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, (
            claim_id, request.form.get('document_type', 'Accident Photo'),
            f'/uploads/claim_{claim_id}_{file.filename}',
            True, ocr_result['extracted_text'], ocr_result['confidence_score']
        ))
        connection.commit()
        cursor.close()
        connection.close()
    
    return jsonify({
        'claim_id': claim_id,
        'ocr_result': ocr_result
    }), 200

@app.route('/api/payments/process', methods=['POST'])
def process_payment():
    """Process payment through payment gateway"""
    data = request.json
    
    required_fields = ['policy_id', 'amount', 'payment_method']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400
    
    # Process payment through gateway
    payment_result = PaymentGatewayAPI.process_payment(data)
    
    if payment_result['status'] == 'succeeded':
        # Record payment in database
        connection = get_db_connection()
        if connection:
            cursor = connection.cursor()
            query = """
            INSERT INTO payments 
            (policy_id, customer_id, payment_type, amount, payment_method,
             transaction_id, payment_status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                data['policy_id'], data.get('customer_id', 1), 'Premium',
                data['amount'], data['payment_method'],
                payment_result['transaction_id'], 'Completed'
            ))
            connection.commit()
            cursor.close()
            connection.close()
    
    return jsonify(payment_result), 200

@app.route('/api/vehicle/history/<vin>', methods=['GET'])
def get_vehicle_history(vin):
    """Get vehicle history for auto insurance underwriting"""
    vehicle_data = VehicleDataAPI.get_vehicle_history(vin)
    return jsonify(vehicle_data), 200

def calculate_fraud_score(claim_data):
    """
    Simplified fraud detection algorithm
    In production, use trained ML model
    """
    score = 0.0
    
    # High claim amount
    if claim_data.get('claim_amount', 0) > 30000:
        score += 2.5
    
    # Weekend incident (higher fraud rate)
    incident_date = datetime.strptime(claim_data['incident_date'], '%Y-%m-%d')
    if incident_date.weekday() >= 5:
        score += 1.5
    
    # Random factors for simulation
    score += random.uniform(0, 5)
    
    return round(score, 2)

@app.route('/api/analytics/dashboard', methods=['GET'])
def get_dashboard_analytics():
    """Get dashboard analytics data"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = connection.cursor(dictionary=True)
    
    # KPIs
    cursor.execute("SELECT COUNT(*) as total FROM policies WHERE status = 'Active'")
    active_policies = cursor.fetchone()['total']
    
    cursor.execute("SELECT SUM(premium_amount) as total FROM policies WHERE status = 'Active'")
    total_premium = cursor.fetchone()['total'] or 0
    
    cursor.execute("SELECT COUNT(*) as total FROM claims WHERE status IN ('Filed', 'Under Review')")
    pending_claims = cursor.fetchone()['total']
    
    cursor.execute("SELECT COUNT(*) as total FROM claims WHERE fraud_flag = TRUE")
    fraud_flagged = cursor.fetchone()['total']
    
    # Loss Ratio
    cursor.execute("SELECT SUM(claim_amount) as claims FROM claims WHERE status = 'Settled'")
    total_claims = cursor.fetchone()['claims'] or 0
    loss_ratio = (total_claims / total_premium * 100) if total_premium > 0 else 0
    
    cursor.close()
    connection.close()
    
    return jsonify({
        'kpis': {
            'active_policies': active_policies,
            'total_premium': float(total_premium),
            'pending_claims': pending_claims,
            'fraud_flagged': fraud_flagged,
            'loss_ratio': round(loss_ratio, 2)
        },
        'timestamp': datetime.now().isoformat()
    }), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
