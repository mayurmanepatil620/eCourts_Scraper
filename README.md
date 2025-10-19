The project's core functionality is centered around a powerful scraper built with Selenium. It allows users to search for a specific case 
using either its unique 16-digit CNR (Case Number Record) or by its specific details, such as case type, number, and year. A key feature 
is its ability to check if a case is listed for hearing on the current day or the following day. If a case is found in the cause list, 
the tool extracts and displays essential information like its serial number and the name of the court where it will be heard. As a bonus 
feature, the application can also download associated case documents in PDF format if they are available on the portal.

Structurally, the project is well-organized into a modular src package. This separates the logic for the scraper, file downloader, 
command-line interface (CLI), and a web API into distinct, manageable files.
