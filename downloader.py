# src/downloader.py

import requests
import os
from pathlib import Path
from urllib.parse import urlparse

from src.utils import setup_logging, sanitize_filename
from datetime import datetime

class ECourtsDownloader:
    """Handles file downloads from the eCourts portal."""
    
    def __init__(self, output_directory="output"):
        self.output_dir = Path(output_directory)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.logger = setup_logging()
        
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        })
    
    def download_case_pdf(self, case_info, filename=None):
        """Downloads the PDF for a given case if available."""
        if not case_info.get('pdf_available') or not case_info.get('pdf_url'):
            self.logger.warning("PDF not available or URL not found for this case.")
            return None
        
        pdf_url = case_info['pdf_url']
        
        if not filename:
            case_id = case_info.get('search_identifier', 'unknown_case')
            timestamp = datetime.now().strftime('%Y%m%d')
            filename = f"case_{sanitize_filename(case_id)}_{timestamp}.pdf"
        
        if not filename.lower().endswith('.pdf'):
            filename += '.pdf'
        
        filepath = self.output_dir / filename
        
        try:
            response = self.session.get(pdf_url, stream=True, timeout=30)
            response.raise_for_status()
            
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            self.logger.info(f"Successfully downloaded PDF to: {filepath}")
            return str(filepath)
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Failed to download PDF from {pdf_url}: {e}")
            return None

    def download_cause_list(self, court_code, target_date):
        """
        Placeholder for cause list download functionality.
        """
        self.logger.warning("download_cause_list is not implemented yet.")
        raise NotImplementedError("Cause list download functionality is not yet implemented.")