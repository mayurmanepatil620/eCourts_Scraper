# src/cli.py

import click
import json
from datetime import date, timedelta
from src.scraper import ECourtsScraper
from src.downloader import ECourtsDownloader

@click.group()
def main():
   
    pass

@main.command()
@click.option('--cnr', default=None, help='CNR number of the case.')
@click.option('--case-type', default=None, help='Case type (e.g., RC, CS).')
@click.option('--number', default=None, help='Case number.')
@click.option('--year', default=None, help='Case year.')
@click.option('--today', 'check_date', flag_value='today', default=True, help='Check listing for today (default).')
@click.option('--tomorrow', 'check_date', flag_value='tomorrow', help='Check listing for tomorrow.')
@click.option('--download-pdf', is_flag=True, help='Download case PDF if available.')
@click.option('-v', '--verbose', is_flag=True, help='Enable verbose browser mode (non-headless).')
def check(cnr, case_type, number, year, check_date, download_pdf, verbose):
    
    scraper = ECourtsScraper(verbose=verbose)
    downloader = ECourtsDownloader()

    target_date = date.today()
    if check_date == 'tomorrow':
        target_date = date.today() + timedelta(days=1)

    if not (cnr or (case_type and number and year)):
        click.echo("❌ Error: Please provide either --cnr or all of --case-type, --number, and --year.", err=True)
        return

    params = {'cnr': cnr} if cnr else {
        'case_type': case_type,
        'case_number': number,
        'case_year': year
        # Note: A real implementation would also need state, district, court, etc.
    }

    click.echo(f"🔍 Searching for case listed on {target_date.strftime('%d-%m-%Y')}...")
    case_info = scraper.search_case(params, target_date=target_date)

    if not case_info or not case_info.get('listing_info', {}).get('is_listed'):
        click.echo("⚠️ Case not found or not listed for the specified date.")
        return

    click.echo("\n" + "="*20)
    click.echo("✅ Case Found!")
    click.echo(f"  Date: {case_info['listing_info']['date']}")
    click.echo(f"  Court: {case_info['listing_info']['court_name']}")
    click.echo(f"  Serial No: {case_info['listing_info']['serial_number']}")
    click.echo(f"  Judge: {case_info['listing_info']['judge_name']}")
    click.echo("="*20 + "\n")


    if download_pdf:
        if case_info.get('pdf_available'):
            click.echo("📥 Downloading PDF...")
            file_path = downloader.download_case_pdf(case_info)
            if file_path:
                click.echo(f"📄 PDF downloaded successfully: {file_path}")
            else:
                click.echo("❌ Failed to download PDF.", err=True)
        else:
            click.echo("❌ PDF not available for this case.")

if __name__ == "__main__":
    main()