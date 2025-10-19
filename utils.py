# src/utils.py

import logging
import re
from datetime import datetime

def setup_logging(log_file='ecourts.log'):
    """Setup logger for consistent logging."""
    logger = logging.getLogger('ECourts')
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        # Add a console handler for immediate feedback
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(logging.Formatter('%(levelname)s: %(message)s'))
        logger.addHandler(console_handler)
        
        # Add a file handler for persistent logs
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
        logger.addHandler(file_handler)
    return logger

def normalize_text(text):
    """Normalize spacing and remove special characters."""
    return re.sub(r'\s+', ' ', text.strip()) if text else ''

def parse_date(date_str):
    """Convert string to datetime.date, handling multiple formats."""
    if not date_str:
        return None
    for fmt in ('%d-%m-%Y', '%d/%m/%Y', '%Y-%m-%d'):
        try:
            return datetime.strptime(date_str.strip(), fmt).date()
        except (ValueError, TypeError):
            continue
    return None

def sanitize_filename(name):
    """Make filenames safe for saving."""
    return re.sub(r'[^a-zA-Z0-9_.-]', '_', str(name))