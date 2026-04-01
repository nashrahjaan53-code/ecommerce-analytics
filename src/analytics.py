"""
Analytics Engine
RFM analysis, cohort analysis, segmentation
"""
import pandas as pd
import numpy as np
from datetime import datetime

class AnalyticsEngine:
    def __init__(self, db):
        self.db = db
    
    def get_rfm_analysis(self):
        """Calculate RFM (Recency, Frequency, Monetary) segmentation"""
        query = '''
        SELECT 
            c.customer_id,
            c.customer_name,
            c.country,
            COUNT(DISTINCT o.order_id) as frequency,
            SUM(o.total_amount) as monetary,
            MAX(o.order_date) as last_purchase_date
        FROM customers c
        LEFT JOIN orders o ON c.customer_id = o.customer_id AND o.status = 'Completed'
        GROUP BY c.customer_id
        '''
        rfm_df = self.db.get_data(query)
        
        if len(rfm_df) == 0:
            return pd.DataFrame()
        
        # Calculate recency (days since last purchase)
        rfm_df['last_purchase_date'] = pd.to_datetime(rfm_df['last_purchase_date'])
        today = pd.to_datetime(datetime.now().date())
        rfm_df['recency'] = (today - rfm_df['last_purchase_date']).dt.days
        rfm_df['recency'] = rfm_df['recency'].fillna(999)  # Never purchased
        rfm_df['frequency'] = rfm_df['frequency'].fillna(0).astype(int)
        rfm_df['monetary'] = rfm_df['monetary'].fillna(0)
        
        # Segment into quintiles with fill_value for missing
        rfm_df['r_score'] = pd.cut(rfm_df['recency'], bins=5, labels=[5, 4, 3, 2, 1], duplicates='drop').astype('float64').fillna(3).astype('int64')
        rfm_df['f_score'] = pd.cut(rfm_df['frequency'], bins=5, labels=[1, 2, 3, 4, 5], duplicates='drop').astype('float64').fillna(3).astype('int64')
        rfm_df['m_score'] = pd.cut(rfm_df['monetary'], bins=5, labels=[1, 2, 3, 4, 5], duplicates='drop').astype('float64').fillna(3).astype('int64')
        
        # Create RFM score
        rfm_df['rfm_score'] = (rfm_df['r_score'] + rfm_df['f_score'] + rfm_df['m_score'])
        
        # Segment customers
        def segment_customer(score):
            if score >= 13: return 'Champions'
            elif score >= 11: return 'Loyal'
            elif score >= 9: return 'Potential'
            elif score >= 7: return 'At-Risk'
            else: return 'Lost'
        
        rfm_df['segment'] = rfm_df['rfm_score'].apply(segment_customer)
        
        return rfm_df
    
    def get_cohort_analysis(self):
        """Calculate customer cohorts by signup month"""
        query = '''
        SELECT 
            c.customer_id,
            c.signup_date,
            o.order_date,
            o.total_amount
        FROM customers c
        LEFT JOIN orders o ON c.customer_id = o.customer_id AND o.status = 'Completed'
        '''
        df = self.db.get_data(query)
        
        if len(df) == 0:
            return pd.DataFrame()
        
        df['signup_date'] = pd.to_datetime(df['signup_date'])
        df['order_date'] = pd.to_datetime(df['order_date'])
        df['cohort_month'] = df['signup_date'].dt.to_period('M')
        df['order_month'] = df['order_date'].dt.to_period('M')
        
        # Calculate months since signup
        df['months_since'] = (df['order_month'] - df['cohort_month']).apply(lambda x: x.n if pd.notna(x) else -1)
        
        cohort_data = df[df['months_since'] >= 0].groupby(['cohort_month', 'months_since']).size().unstack(fill_value=0)
        
        return cohort_data
    
    def get_product_analytics(self):
        """Analyze product performance"""
        query = '''
        SELECT 
            p.product_id,
            p.product_name,
            p.category,
            p.price,
            p.cost,
            COUNT(oi.item_id) as units_sold,
            SUM(oi.quantity * oi.unit_price) as revenue,
            SUM(oi.quantity * (oi.unit_price - p.cost)) as profit
        FROM products p
        LEFT JOIN order_items oi ON p.product_id = oi.product_id
        GROUP BY p.product_id
        ORDER BY revenue DESC
        '''
        products = self.db.get_data(query)
        
        if len(products) >0:
            products['revenue'] = products['revenue'].fillna(0).round(2)
            products['profit'] = products['profit'].fillna(0).round(2)
            products['profit_margin'] = (products['profit'] / products['revenue']).fillna(0).round(3)
            products['units_sold'] = products['units_sold'].fillna(0).astype(int)
        
        return products
    
    def get_geographic_analysis(self):
        """Analyze sales by geographic regions"""
        query = '''
        SELECT 
            c.country,
            c.region,
            COUNT(DISTINCT c.customer_id) as total_customers,
            COUNT(DISTINCT o.order_id) as total_orders,
            SUM(o.total_amount) as total_revenue,
            AVG(o.total_amount) as avg_order_value
        FROM customers c
        LEFT JOIN orders o ON c.customer_id = o.customer_id AND o.status = 'Completed'
        GROUP BY c.country, c.region
        ORDER BY total_revenue DESC
        '''
        geo = self.db.get_data(query)
        
        if len(geo) > 0:
            geo['total_revenue'] = geo['total_revenue'].fillna(0).round(2)
            geo['avg_order_value'] = geo['avg_order_value'].fillna(0).round(2)
        
        return geo
    
    def get_kpis(self):
        """Calculate key performance indicators"""
        query_orders = '''SELECT COUNT(*) as total_orders, SUM(total_amount) as total_revenue 
                          FROM orders WHERE status = 'Completed' '''
        query_customers = '''SELECT COUNT(*) as total_customers FROM customers'''
        query_repeats = '''SELECT COUNT(DISTINCT customer_id) as repeat_customers 
                           FROM (SELECT customer_id, COUNT(*) as cnt 
                                 FROM orders WHERE status = 'Completed' 
                                 GROUP BY customer_id HAVING cnt > 1)'''
        
        orders_data = self.db.get_data(query_orders).iloc[0]
        customer_data = self.db.get_data(query_customers).iloc[0]
        repeat_data = self.db.get_data(query_repeats).iloc[0]
        
        total_orders = orders_data['total_orders'] or 0
        total_revenue = orders_data['total_revenue'] or 0
        total_customers = customer_data['total_customers'] or 0
        repeat_customers = repeat_data['repeat_customers'] or 0
        
        return {
            'total_revenue': round(total_revenue, 2),
            'total_orders': int(total_orders),
            'total_customers': int(total_customers),
            'avg_order_value': round(total_revenue / max(total_orders, 1), 2),
            'repeat_rate': round(repeat_customers / max(total_customers, 1) * 100, 2),
            'revenue_per_customer': round(total_revenue / max(total_customers, 1), 2)
        }
