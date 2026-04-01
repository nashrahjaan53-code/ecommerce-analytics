"""
E-commerce Database Operations
Handles SQLite database creation, data loading, and queries
"""
import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import numpy as np
from pathlib import Path

class ECommerceDB:
    def __init__(self, db_path='data/ecommerce.db'):
        self.db_path = db_path
        self.conn = None
    
    def connect(self):
        """Connect to SQLite database"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        return self.conn
    
    def disconnect(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
    
    def create_tables(self):
        """Create database schema"""
        cursor = self.conn.cursor()
        
        # Customers table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY,
                customer_name TEXT NOT NULL,
                email TEXT UNIQUE,
                country TEXT,
                region TEXT,
                signup_date DATE,
                customer_lifetime_value REAL
            )
        ''')
        
        # Products table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                product_id INTEGER PRIMARY KEY,
                product_name TEXT NOT NULL,
                category TEXT,
                price REAL,
                cost REAL
            )
        ''')
        
        # Orders table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                order_id INTEGER PRIMARY KEY,
                customer_id INTEGER,
                order_date DATE,
                total_amount REAL,
                status TEXT,
                FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
            )
        ''')
        
        # Order items table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS order_items (
                item_id INTEGER PRIMARY KEY,
                order_id INTEGER,
                product_id INTEGER,
                quantity INTEGER,
                unit_price REAL,
                FOREIGN KEY (order_id) REFERENCES orders(order_id),
                FOREIGN KEY (product_id) REFERENCES products(product_id)
            )
        ''')
        
        self.conn.commit()
    
    def generate_sample_data(self):
        """Generate realistic e-commerce sample data"""
        np.random.seed(42)
        
        # Generate customers
        countries = ['USA', 'UK', 'Canada', 'Australia', 'Germany', 'France', 'Japan', 'India']
        regions = ['North', 'South', 'East', 'West', 'Central']
        
        n_customers = 500
        customers = []
        for i in range(1, n_customers + 1):
            signup_date = datetime.now() - timedelta(days=np.random.randint(30, 730))
            customers.append({
                'customer_id': i,
                'customer_name': f'Customer_{i}',
                'email': f'customer{i}@ecommerce.com',
                'country': np.random.choice(countries),
                'region': np.random.choice(regions),
                'signup_date': signup_date.date()
            })
        
        # Generate products
        categories = ['Electronics', 'Fashion', 'Home', 'Books', 'Sports', 'Beauty']
        product_names = [
            'Wireless Headphones', 'Smart Watch', 'USB Cable', 'Phone Case',
            'T-Shirt', 'Jeans', 'Jacket', 'Shoes',
            'Table Lamp', 'Pillow', 'Coffee Maker', 'Plate Set',
            'Python Book', 'Data Science Book', 'Business Novel', 'Cookbook',
            'Running Shoes', 'Yoga Mat', 'Dumbbell', 'Basketball',
            'Face Cream', 'Shampoo', 'Toothbrush', 'Soap'
        ]
        
        products = []
        for i in range(1, 25):
            cost = np.random.randint(10, 100)
            price = cost * np.random.uniform(1.5, 3.0)
            products.append({
                'product_id': i,
                'product_name': product_names[i-1],
                'category': product_names[i-1].split()[0] if i % 4 == 0 else np.random.choice(categories),
                'price': round(price, 2),
                'cost': cost
            })
        
        # Generate orders
        orders = []
        order_items = []
        order_id = 1
        item_id = 1
        
        for customer_id in range(1, n_customers + 1):
            n_orders = np.random.randint(1, 8)
            for _ in range(n_orders):
                order_date = datetime.now() - timedelta(days=np.random.randint(0, 365))
                n_items = np.random.randint(1, 5)
                total_amount = 0
                
                for _ in range(n_items):
                    product_id = np.random.randint(1, 25)
                    quantity = np.random.randint(1, 4)
                    unit_price = float([p['price'] for p in products if p['product_id'] == product_id][0])
                    total_amount += quantity * unit_price
                    
                    order_items.append({
                        'item_id': item_id,
                        'order_id': order_id,
                        'product_id': product_id,
                        'quantity': quantity,
                        'unit_price': unit_price
                    })
                    item_id += 1
                
                orders.append({
                    'order_id': order_id,
                    'customer_id': customer_id,
                    'order_date': order_date.date(),
                    'total_amount': round(total_amount, 2),
                    'status': np.random.choice(['Completed', 'Completed', 'Completed', 'Cancelled', 'Pending'])
                })
                order_id += 1
        
        # Insert data into database
        cursor = self.conn.cursor()
        cursor.executemany('INSERT INTO customers VALUES (:customer_id, :customer_name, :email, :country, :region, :signup_date, NULL)', customers)
        cursor.executemany('INSERT INTO products VALUES (:product_id, :product_name, :category, :price, :cost)', products)
        cursor.executemany('INSERT INTO orders VALUES (:order_id, :customer_id, :order_date, :total_amount, :status)', orders)
        cursor.executemany('INSERT INTO order_items VALUES (:item_id, :order_id, :product_id, :quantity, :unit_price)', order_items)
        
        self.conn.commit()
        print(f"✓ Generated {n_customers} customers, {len(products)} products, {order_id-1} orders")
    
    def get_data(self, query):
        """Execute SQL query and return as DataFrame"""
        return pd.read_sql_query(query, self.conn)
    
    def execute(self, query, params=None):
        """Execute INSERT/UPDATE/DELETE query"""
        cursor = self.conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        self.conn.commit()
