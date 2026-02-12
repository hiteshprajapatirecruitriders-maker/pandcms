"""
Sample Data Generator for P&C Insurance Database
Generates 1000+ realistic records for MySQL database
"""

import random
import string
from datetime import datetime, timedelta
import json
import mysql.connector
from mysql.connector import Error

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'database': 'insurance_db',
    'user': 'root',
    'password': 'your_password'  # Update with your MySQL password
}

class DataGenerator:
    def __init__(self):
        self.connection = None
        
        # Sample data pools
        self.first_names = [
            "James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda",
            "William", "Elizabeth", "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica",
            "Thomas", "Sarah", "Charles", "Karen", "Christopher", "Nancy", "Daniel", "Lisa",
            "Matthew", "Betty", "Anthony", "Margaret", "Donald", "Sandra", "Mark", "Ashley"
        ]
        
        self.last_names = [
            "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
            "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas",
            "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson", "White", "Harris"
        ]
        
        self.cities = {
            'NY': ['New York', 'Buffalo', 'Rochester', 'Albany', 'Syracuse'],
            'CA': ['Los Angeles', 'San Francisco', 'San Diego', 'San Jose', 'Sacramento'],
            'TX': ['Houston', 'Dallas', 'Austin', 'San Antonio', 'Fort Worth'],
            'FL': ['Miami', 'Tampa', 'Orlando', 'Jacksonville', 'Fort Lauderdale'],
            'IL': ['Chicago', 'Aurora', 'Naperville', 'Rockford', 'Joliet'],
            'PA': ['Philadelphia', 'Pittsburgh', 'Allentown', 'Erie', 'Reading'],
            'OH': ['Columbus', 'Cleveland', 'Cincinnati', 'Toledo', 'Akron'],
            'GA': ['Atlanta', 'Augusta', 'Columbus', 'Savannah', 'Athens'],
            'MI': ['Detroit', 'Grand Rapids', 'Warren', 'Ann Arbor', 'Lansing'],
            'AZ': ['Phoenix', 'Tucson', 'Mesa', 'Chandler', 'Scottsdale']
        }
        
        self.streets = [
            "Main St", "Oak Ave", "Maple Dr", "Cedar Ln", "Pine Rd", "Elm St",
            "Washington Blvd", "Park Ave", "Lake Dr", "Hill St", "River Rd", "Forest Ave"
        ]
        
        self.vehicle_makes = ["Toyota", "Honda", "Ford", "Chevrolet", "Nissan", "BMW", "Mercedes", "Audi", "Tesla", "Lexus"]
        self.vehicle_models = {
            "Toyota": ["Camry", "Corolla", "RAV4", "Highlander"],
            "Honda": ["Civic", "Accord", "CR-V", "Pilot"],
            "Ford": ["F-150", "Mustang", "Explorer", "Escape"],
            "Chevrolet": ["Silverado", "Equinox", "Malibu", "Traverse"],
            "Nissan": ["Altima", "Rogue", "Sentra", "Pathfinder"],
            "BMW": ["3 Series", "5 Series", "X3", "X5"],
            "Mercedes": ["C-Class", "E-Class", "GLE", "GLC"],
            "Audi": ["A4", "A6", "Q5", "Q7"],
            "Tesla": ["Model 3", "Model Y", "Model S", "Model X"],
            "Lexus": ["ES", "RX", "NX", "IS"]
        }
    
    def connect_db(self):
        """Create database connection"""
        try:
            self.connection = mysql.connector.connect(**DB_CONFIG)
            if self.connection.is_connected():
                print("Successfully connected to MySQL database")
                return True
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            return False
    
    def close_connection(self):
        """Close database connection"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("MySQL connection closed")
    
    def generate_email(self, first_name, last_name):
        """Generate email address"""
        domains = ['gmail.com', 'yahoo.com', 'outlook.com', 'company.com', 'email.com']
        return f"{first_name.lower()}.{last_name.lower()}@{random.choice(domains)}"
    
    def generate_phone(self):
        """Generate phone number"""
        return f"+1-{random.randint(200, 999)}-{random.randint(200, 999)}-{random.randint(1000, 9999)}"
    
    def generate_policy_number(self):
        """Generate unique policy number"""
        return f"POL-{random.randint(100000, 999999)}"
    
    def generate_claim_number(self):
        """Generate unique claim number"""
        return f"CLM-{random.randint(100000, 999999)}"
    
    def generate_quote_number(self):
        """Generate unique quote number"""
        return f"QTE-{random.randint(100000, 999999)}"
    
    def generate_vin(self):
        """Generate Vehicle Identification Number"""
        chars = string.ascii_uppercase + string.digits
        return ''.join(random.choices(chars, k=17))
    
    def random_date(self, start_date, end_date):
        """Generate random date between start and end"""
        delta = end_date - start_date
        random_days = random.randint(0, delta.days)
        return start_date + timedelta(days=random_days)
    
    def insert_customers(self, num_customers=1000):
        """Insert sample customers"""
        cursor = self.connection.cursor()
        customers_data = []
        
        for i in range(num_customers):
            first_name = random.choice(self.first_names)
            last_name = random.choice(self.last_names)
            state = random.choice(list(self.cities.keys()))
            city = random.choice(self.cities[state])
            
            customer = (
                first_name,
                last_name,
                self.generate_email(first_name, last_name) + str(i),  # Ensure uniqueness
                self.generate_phone(),
                self.random_date(datetime(1950, 1, 1), datetime(2000, 12, 31)).date(),
                f"{random.randint(100, 9999)} {random.choice(self.streets)}",
                None if random.random() > 0.3 else f"Apt {random.randint(1, 500)}",
                city,
                state,
                f"{random.randint(10000, 99999)}",
                'USA',
                random.choice(['Individual', 'Business']),
                random.randint(550, 850),
                random.choice(['Low', 'Medium', 'High', 'Very High']),
                self.random_date(datetime(2020, 1, 1), datetime.now())
            )
            customers_data.append(customer)
        
        query = """
        INSERT INTO customers 
        (first_name, last_name, email, phone, date_of_birth, address_line1, address_line2, 
         city, state, zip_code, country, customer_type, credit_score, risk_category, registration_date)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        cursor.executemany(query, customers_data)
        self.connection.commit()
        print(f"Inserted {cursor.rowcount} customers")
        cursor.close()
    
    def insert_agents(self, num_agents=50):
        """Insert sample agents"""
        cursor = self.connection.cursor()
        agents_data = []
        
        for i in range(num_agents):
            first_name = random.choice(self.first_names)
            last_name = random.choice(self.last_names)
            
            agent = (
                first_name,
                last_name,
                f"agent.{first_name.lower()}.{last_name.lower()}{i}@insurance.com",
                self.generate_phone(),
                f"LIC-{random.randint(100000, 999999)}",
                random.choice(['Northeast', 'Southeast', 'Midwest', 'Southwest', 'West']),
                self.random_date(datetime(2015, 1, 1), datetime(2023, 12, 31)).date(),
                round(random.uniform(5.0, 15.0), 2),
                round(random.uniform(3.0, 5.0), 2),
                random.randint(50, 200)
            )
            agents_data.append(agent)
        
        query = """
        INSERT INTO agents 
        (first_name, last_name, email, phone, license_number, region, hire_date, 
         commission_rate, performance_rating, total_policies_sold)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        cursor.executemany(query, agents_data)
        self.connection.commit()
        print(f"Inserted {cursor.rowcount} agents")
        cursor.close()
    
    def insert_policies(self, num_policies=1000):
        """Insert sample policies"""
        cursor = self.connection.cursor()
        
        # Get customer and agent IDs
        cursor.execute("SELECT customer_id FROM customers")
        customer_ids = [row[0] for row in cursor.fetchall()]
        
        cursor.execute("SELECT agent_id FROM agents")
        agent_ids = [row[0] for row in cursor.fetchall()]
        
        policies_data = []
        auto_details = []
        home_details = []
        
        for i in range(num_policies):
            policy_type = random.choice(['Auto', 'Home', 'Renters', 'Commercial Property', 'Business Liability'])
            issue_date = self.random_date(datetime(2020, 1, 1), datetime.now())
            effective_date = issue_date + timedelta(days=random.randint(1, 30))
            expiry_date = effective_date + timedelta(days=365)
            
            premium_ranges = {
                'Auto': (800, 3000),
                'Home': (1200, 5000),
                'Renters': (300, 800),
                'Commercial Property': (5000, 20000),
                'Business Liability': (3000, 15000)
            }
            
            premium = round(random.uniform(*premium_ranges[policy_type]), 2)
            coverage = premium * random.randint(100, 500)
            
            policy = (
                self.generate_policy_number(),
                random.choice(customer_ids),
                random.choice(agent_ids),
                policy_type,
                issue_date.date(),
                effective_date.date(),
                expiry_date.date(),
                premium,
                coverage,
                random.choice([250, 500, 1000, 2500, 5000]),
                random.choice(['Active', 'Active', 'Active', 'Pending', 'Expired', 'Cancelled']),
                random.choice(['Monthly', 'Quarterly', 'Semi-Annual', 'Annual']),
                random.choice([True, False]),
                round(random.uniform(1, 10), 2),
                round(random.uniform(1, 10), 2)
            )
            policies_data.append(policy)
        
        query = """
        INSERT INTO policies 
        (policy_number, customer_id, agent_id, policy_type, issue_date, effective_date, 
         expiry_date, premium_amount, coverage_amount, deductible, status, payment_frequency,
         auto_renewal, underwriting_score, risk_score)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        cursor.executemany(query, policies_data)
        self.connection.commit()
        print(f"Inserted {cursor.rowcount} policies")
        
        # Insert auto and home policy details
        cursor.execute("SELECT policy_id, policy_type FROM policies WHERE policy_type IN ('Auto', 'Home')")
        policies = cursor.fetchall()
        
        for policy_id, policy_type in policies:
            if policy_type == 'Auto':
                make = random.choice(self.vehicle_makes)
                auto_detail = (
                    policy_id,
                    make,
                    random.choice(self.vehicle_models[make]),
                    random.randint(2015, 2024),
                    self.generate_vin(),
                    round(random.uniform(15000, 80000), 2),
                    random.randint(5000, 25000),
                    random.choice(['Personal', 'Business', 'Commute']),
                    f"DL{random.randint(10000000, 99999999)}",
                    random.choice(list(self.cities.keys())),
                    random.randint(0, 3),
                    random.randint(0, 5)
                )
                auto_details.append(auto_detail)
            
            elif policy_type == 'Home':
                dwelling = round(random.uniform(200000, 800000), 2)
                home_detail = (
                    policy_id,
                    random.choice(['Single Family', 'Condo', 'Townhouse', 'Multi-Family']),
                    random.randint(1950, 2023),
                    random.randint(1000, 5000),
                    random.randint(2, 6),
                    random.randint(1, 5),
                    dwelling,
                    dwelling * 0.5,
                    round(random.uniform(100000, 500000), 2),
                    random.choice([True, False]),
                    random.choice([True, False]),
                    random.randint(0, 30)
                )
                home_details.append(home_detail)
        
        if auto_details:
            auto_query = """
            INSERT INTO auto_policy_details 
            (policy_id, vehicle_make, vehicle_model, vehicle_year, vin, vehicle_value,
             annual_mileage, primary_use, driver_license_number, driver_license_state,
             accidents_last_3_years, violations_last_3_years)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.executemany(auto_query, auto_details)
            self.connection.commit()
            print(f"Inserted {len(auto_details)} auto policy details")
        
        if home_details:
            home_query = """
            INSERT INTO home_policy_details 
            (policy_id, property_type, construction_year, square_footage, num_bedrooms,
             num_bathrooms, dwelling_coverage, personal_property_coverage, liability_coverage,
             has_security_system, has_fire_alarm, roof_age)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.executemany(home_query, home_details)
            self.connection.commit()
            print(f"Inserted {len(home_details)} home policy details")
        
        cursor.close()
    
    def insert_claims(self, num_claims=1000):
        """Insert sample claims"""
        cursor = self.connection.cursor()
        
        # Get policy and customer IDs
        cursor.execute("""
            SELECT p.policy_id, p.customer_id, a.agent_id 
            FROM policies p 
            LEFT JOIN agents a ON p.agent_id = a.agent_id 
            WHERE p.status = 'Active'
        """)
        policies = cursor.fetchall()
        
        if not policies:
            print("No active policies found. Skipping claims insertion.")
            cursor.close()
            return
        
        claims_data = []
        fraud_log_data = []
        
        for i in range(min(num_claims, len(policies))):
            policy_id, customer_id, agent_id = random.choice(policies)
            
            incident_date = self.random_date(datetime(2022, 1, 1), datetime.now())
            filed_date = incident_date + timedelta(days=random.randint(0, 10))
            
            claim_type = random.choice([
                'Auto Accident', 'Theft', 'Fire', 'Water Damage', 'Vandalism',
                'Natural Disaster', 'Liability', 'Medical', 'Property Damage', 'Other'
            ])
            
            claim_amount = round(random.uniform(500, 50000), 2)
            approved_amount = claim_amount * random.uniform(0.6, 1.0) if random.random() > 0.2 else 0
            status = random.choice(['Filed', 'Under Review', 'Investigating', 'Approved', 'Rejected', 'Settled', 'Closed'])
            
            # Generate fraud score (5% high fraud probability)
            fraud_score = round(random.uniform(0, 10), 2)
            fraud_flag = fraud_score > 7.5
            
            claim = (
                self.generate_claim_number(),
                policy_id,
                customer_id,
                claim_type,
                incident_date.date(),
                filed_date,
                claim_amount,
                round(approved_amount, 2),
                round(approved_amount * 0.95, 2) if status == 'Settled' else 0,
                status,
                agent_id,
                fraud_score,
                fraud_flag,
                random.choice(['Low', 'Medium', 'High', 'Critical']),
                f"{claim_type} incident requiring immediate attention and investigation."
            )
            claims_data.append(claim)
            
            # Create fraud detection log entry
            if fraud_flag:
                fraud_indicators = {
                    'high_claim_amount': claim_amount > 30000,
                    'multiple_claims_history': random.choice([True, False]),
                    'inconsistent_description': random.choice([True, False]),
                    'suspicious_timing': random.choice([True, False])
                }
                
                fraud_entry = (
                    None,  # claim_id will be set after insertion
                    filed_date,
                    json.dumps(fraud_indicators),
                    'v1.0',
                    round(fraud_score / 10, 4),
                    'Critical' if fraud_score > 9 else 'High',
                    True
                )
                fraud_log_data.append(fraud_entry)
        
        query = """
        INSERT INTO claims 
        (claim_number, policy_id, customer_id, claim_type, incident_date, filed_date,
         claim_amount, approved_amount, settled_amount, status, adjuster_id, fraud_score,
         fraud_flag, priority, description)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        cursor.executemany(query, claims_data)
        self.connection.commit()
        print(f"Inserted {cursor.rowcount} claims")
        
        # Insert fraud detection logs
        if fraud_log_data:
            cursor.execute("SELECT claim_id FROM claims WHERE fraud_flag = TRUE ORDER BY claim_id")
            fraud_claim_ids = [row[0] for row in cursor.fetchall()]
            
            fraud_query = """
            INSERT INTO fraud_detection_log 
            (claim_id, detection_date, fraud_indicators, ml_model_version, 
             fraud_probability, risk_level, flagged_for_review)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            
            fraud_data_with_ids = []
            for i, fraud_entry in enumerate(fraud_log_data):
                if i < len(fraud_claim_ids):
                    entry_with_id = (fraud_claim_ids[i],) + fraud_entry[1:]
                    fraud_data_with_ids.append(entry_with_id)
            
            if fraud_data_with_ids:
                cursor.executemany(fraud_query, fraud_data_with_ids)
                self.connection.commit()
                print(f"Inserted {len(fraud_data_with_ids)} fraud detection logs")
        
        cursor.close()
    
    def insert_quotes(self, num_quotes=500):
        """Insert sample quotes"""
        cursor = self.connection.cursor()
        
        cursor.execute("SELECT customer_id FROM customers")
        customer_ids = [row[0] for row in cursor.fetchall()]
        
        cursor.execute("SELECT agent_id FROM agents")
        agent_ids = [row[0] for row in cursor.fetchall()]
        
        quotes_data = []
        
        for i in range(num_quotes):
            policy_type = random.choice(['Auto', 'Home', 'Renters', 'Commercial Property', 'Business Liability'])
            
            premium_ranges = {
                'Auto': (800, 3000),
                'Home': (1200, 5000),
                'Renters': (300, 800),
                'Commercial Property': (5000, 20000),
                'Business Liability': (3000, 15000)
            }
            
            premium = round(random.uniform(*premium_ranges[policy_type]), 2)
            coverage = premium * random.randint(100, 500)
            
            created_date = self.random_date(datetime(2023, 1, 1), datetime.now())
            valid_until = created_date + timedelta(days=30)
            
            quote = (
                self.generate_quote_number(),
                random.choice(customer_ids),
                random.choice(agent_ids),
                policy_type,
                coverage,
                random.choice([250, 500, 1000, 2500, 5000]),
                premium,
                random.choice(['Draft', 'Sent', 'Accepted', 'Declined', 'Expired']),
                valid_until.date(),
                created_date
            )
            quotes_data.append(quote)
        
        query = """
        INSERT INTO quotes 
        (quote_number, customer_id, agent_id, policy_type, coverage_amount, deductible,
         quoted_premium, quote_status, valid_until, created_date)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        cursor.executemany(query, quotes_data)
        self.connection.commit()
        print(f"Inserted {cursor.rowcount} quotes")
        cursor.close()
    
    def insert_payments(self, num_payments=800):
        """Insert sample payments"""
        cursor = self.connection.cursor()
        
        cursor.execute("""
            SELECT p.policy_id, p.customer_id, p.premium_amount 
            FROM policies p 
            WHERE p.status IN ('Active', 'Pending')
        """)
        policies = cursor.fetchall()
        
        if not policies:
            print("No policies found for payments")
            cursor.close()
            return
        
        payments_data = []
        
        for i in range(min(num_payments, len(policies) * 3)):
            policy_id, customer_id, premium_amount = random.choice(policies)
            
            payment = (
                policy_id,
                customer_id,
                random.choice(['Premium', 'Claim Settlement', 'Refund']),
                round(random.uniform(100, premium_amount), 2),
                random.choice(['Credit Card', 'Debit Card', 'ACH', 'Check', 'Wire Transfer']),
                f"TXN-{random.randint(1000000, 9999999)}",
                random.choice(['Completed', 'Completed', 'Pending', 'Failed']),
                self.random_date(datetime(2023, 1, 1), datetime.now())
            )
            payments_data.append(payment)
        
        query = """
        INSERT INTO payments 
        (policy_id, customer_id, payment_type, amount, payment_method, transaction_id,
         payment_status, payment_date)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        cursor.executemany(query, payments_data)
        self.connection.commit()
        print(f"Inserted {cursor.rowcount} payments")
        cursor.close()
    
    def generate_all_data(self):
        """Generate all sample data"""
        if not self.connect_db():
            return False
        
        try:
            print("\n=== Starting Data Generation ===\n")
            self.insert_customers(1000)
            self.insert_agents(50)
            self.insert_policies(1000)
            self.insert_claims(1000)
            self.insert_quotes(500)
            self.insert_payments(800)
            print("\n=== Data Generation Complete ===\n")
            return True
        except Exception as e:
            print(f"Error during data generation: {e}")
            return False
        finally:
            self.close_connection()

if __name__ == "__main__":
    generator = DataGenerator()
    generator.generate_all_data()
