"""
Main Pipeline
Data loading, processing, and analysis
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from src.database import ECommerceDB
from src.analytics import AnalyticsEngine
from src.utils import setup_logging, ensure_directories

def main():
    """Execute main pipeline"""
    logger = setup_logging()
    ensure_directories()
    
    logger.info("🛒 E-commerce Analytics Pipeline Starting...")
    
    # Initialize database
    db = ECommerceDB('data/ecommerce.db')
    db.connect()
    
    # Create tables and generate sample data
    db.create_tables()
    db.generate_sample_data()
    
    # Initialize analytics engine
    analytics = AnalyticsEngine(db)
    
    # Get KPIs
    logger.info("📊 Computing KPIs...")
    kpis = analytics.get_kpis()
    logger.info(f"✓ Total Revenue: ${kpis['total_revenue']:,.2f}")
    logger.info(f"✓ Total Orders: {kpis['total_orders']}")
    logger.info(f"✓ Total Customers: {kpis['total_customers']}")
    logger.info(f"✓ Avg Order Value: ${kpis['avg_order_value']:.2f}")
    logger.info(f"✓ Repeat Rate: {kpis['repeat_rate']:.1f}%")
    
    # Get RFM analysis
    logger.info("👥 Calculating RFM Segmentation...")
    rfm = analytics.get_rfm_analysis()
    logger.info(f"✓ RFM Analysis Complete ({len(rfm)} customers)")
    logger.info(f"  - Champions: {len(rfm[rfm['segment'] == 'Champions'])}")
    logger.info(f"  - Loyal: {len(rfm[rfm['segment'] == 'Loyal'])}")
    logger.info(f"  - Potential: {len(rfm[rfm['segment'] == 'Potential'])}")
    logger.info(f"  - At-Risk: {len(rfm[rfm['segment'] == 'At-Risk'])}")
    logger.info(f"  - Lost: {len(rfm[rfm['segment'] == 'Lost'])}")
    
    # Get product analytics
    logger.info("📦 Analyzing Products...")
    products = analytics.get_product_analytics()
    logger.info(f"✓ Product Analysis Complete ({len(products)} products)")
    logger.info(f"  - Top Product: {products.iloc[0]['product_name']} (${products.iloc[0]['revenue']:.2f})")
    
    # Get geographic analysis
    logger.info("🌍 Geographic Analysis...")
    geo = analytics.get_geographic_analysis()
    logger.info(f"✓ Geographic Analysis Complete ({len(geo)} regions)")
    
    logger.info("✅ Pipeline Complete! Start dashboard with: streamlit run dashboard/app.py")
    
    db.disconnect()

if __name__ == '__main__':
    main()
