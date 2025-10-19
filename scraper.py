# src/scraper.py

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time
from datetime import datetime, date
from urllib.parse import urljoin
import re

from src.utils import setup_logging, normalize_text, parse_date

class ECourtsScraper:
    """Main scraper class for eCourts portal."""
    
    def __init__(self, verbose=False):
        self.base_url = "https://services.ecourts.gov.in/ecourtindia_v6/"
        self.driver = None
        self.verbose = verbose
        self.logger = setup_logging()
    
    def _setup_driver(self):
        """Setup Selenium WebDriver."""
        if self.driver is None:
            chrome_options = Options()
            if not self.verbose:
                chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            
            try:
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
                self.driver.implicitly_wait(10)
            except Exception as e:
                self.logger.error(f"Failed to set up Chrome Driver: {e}")
                raise

    def _close_driver(self):
        """Close Selenium WebDriver."""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def search_case(self, search_params, target_date=None):
        """
        Search for a case using CNR or case details.
        
        Args:
            search_params (dict): Contains 'cnr' OR 'state', 'district', 'court', 'case_type', etc.
            target_date (date): Date to check for listing (default: today).
        
        Returns:
            dict: Case information if found, None otherwise.
        """
        if target_date is None:
            target_date = date.today()
        
        try:
            self._setup_driver()
            self.driver.get(self.base_url)
            
            # --- IMPORTANT ---
            # The eCourts site often has a CAPTCHA. A real-world scraper would need to handle this.
            # For this task, we assume it can be bypassed or solved manually if not in headless mode.
            
            WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            
            case_info = None
            if 'cnr' in search_params and search_params['cnr']:
                self.logger.info(f"Searching by CNR: {search_params['cnr']}")
                case_info = self._search_by_cnr(search_params['cnr'], target_date)
            else:
                self.logger.info("Searching by case details...")
                case_info = self._search_by_case_details(search_params, target_date)
            
            return case_info
            
        except Exception as e:
            self.logger.error(f"An error occurred during case search: {str(e)}")
            return None
        finally:
            self._close_driver()
    
    def _search_by_cnr(self, cnr, target_date):
        """
        NOTE: All element IDs/selectors are placeholders and MUST be verified on the live site.
        """
        try:
            self.driver.find_element(By.ID, "cino").send_keys(cnr)
            # You would need to handle the CAPTCHA here
            # self.driver.find_element(By.ID, "captcha_code").send_keys(solved_captcha)
            self.driver.find_element(By.ID, "search-button").click()
            time.sleep(3)
            return self._parse_case_results(cnr, target_date)
            
        except Exception as e:
            self.logger.error(f"Error in _search_by_cnr: {str(e)}")
            return None

    def _search_by_case_details(self, params, target_date):
        """
        NOTE: This is a complex workflow. All element IDs/selectors are placeholders
        and MUST be verified on the live site. The state/district/court selection
        logic is simplified and needs to be robust.
        """
        try:
            # This workflow is highly dependent on the site's dynamic forms.
            # Example steps:
            Select(self.driver.find_element(By.ID, "state_select")).select_by_visible_text(params['state'])
            time.sleep(2) # Wait for dependent dropdowns to load
            Select(self.driver.find_element(By.ID, "district_select")).select_by_visible_text(params['district'])
            time.sleep(2)
            Select(self.driver.find_element(By.ID, "court_select")).select_by_visible_text(params['court'])
            
            # ... and so on for case type, number, year.
            
            # Generate a pseudo-identifier for tracking
            identifier = f"{params.get('case_type', '')}_{params.get('case_number', '')}_{params.get('case_year', '')}"
            return self._parse_case_results(identifier, target_date, params)
            
        except Exception as e:
            self.logger.error(f"Error in _search_by_case_details: {str(e)}")
            return None

    def _parse_case_results(self, identifier, target_date, case_details=None):
        """
        Parse the search results page.
        NOTE: XPath and text-based searches are brittle and will likely need updates.
        """
        try:
            case_info = {
                'search_identifier': identifier,
                'target_date': target_date.isoformat(),
                'listing_info': {},
                'pdf_available': False
            }

            # Find the "Next Hearing Date"
            date_elements = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'Next Hearing Date')]")
            if not date_elements:
                self.logger.warning("Could not find 'Next Hearing Date' on page.")
                return None

            hearing_date_text = date_elements[0].find_element(By.XPATH, "./following-sibling::td").text
            hearing_date = parse_date(hearing_date_text)

            if hearing_date == target_date:
                self.logger.info(f"Case found for target date: {target_date.isoformat()}")
                case_info['listing_info'] = {
                    'is_listed': True,
                    'date': hearing_date.isoformat(),
                    'court_name': self._extract_text_by_label('Court'),
                    'serial_number': self._extract_text_by_label('Serial No'),
                    'judge_name': self._extract_text_by_label('Coram')
                }
            else:
                self.logger.info(f"Case not listed on target date. Next hearing: {hearing_date}")
                return None

            # Check for PDF links
            pdf_links = self.driver.find_elements(By.PARTIAL_LINK_TEXT, "pdf")
            if pdf_links:
                case_info['pdf_available'] = True
                case_info['pdf_url'] = pdf_links[0].get_attribute('href')
            
            return case_info

        except Exception as e:
            self.logger.error(f"Error parsing case results: {str(e)}")
            return None

    def _extract_text_by_label(self, label):
        """Helper to find text next to a label (e.g., 'Court Name: [Value]')."""
        try:
            element = self.driver.find_element(By.XPATH, f"//*[contains(text(), '{label}')]/following-sibling::td")
            return normalize_text(element.text)
        except Exception:
            return "Not found"

    def get_cause_list(self, court_code, target_date=None):
        """
        Placeholder for cause list download functionality.
        This is a complex feature that requires a dedicated implementation.
        """
        self.logger.warning("get_cause_list is not implemented yet.")
        raise NotImplementedError("Cause list download functionality is not yet implemented.")