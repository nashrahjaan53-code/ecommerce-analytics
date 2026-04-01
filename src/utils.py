"""
Utility functions
"""
import logging
from pathlib import Path

def setup_logging():
    """Configure logging"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    return logging.getLogger(__name__)

def ensure_directories():
    """Create necessary directories"""
    Path('data').mkdir(exist_ok=True)
    Path('dashboard').mkdir(exist_ok=True)
