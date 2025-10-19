# src/webapi.py

from flask import Flask, request, jsonify
from datetime import date, timedelta
from src.scraper import ECourtsScraper

app = Flask(__name__)

@app.route("/search", methods=["GET"])
def search_case_api():

    args = request.args
    cnr = args.get("cnr")
    case_type = args.get("case_type")
    case_number = args.get("number")
    case_year = args.get("year")
    check_date = args.get("date", "today") # Default to today

    if not (cnr or (case_type and case_number and case_year)):
        return jsonify({"error": "Missing required parameters. Provide 'cnr' or 'case_type', 'number', and 'year'."}), 400

    target_date = date.today()
    if check_date.lower() == 'tomorrow':
        target_date = date.today() + timedelta(days=1)
    
    params = {'cnr': cnr} if cnr else {
        'case_type': case_type,
        'case_number': case_number,
        'case_year': case_year
    }
    
    # Using verbose=False for API to ensure it runs headless
    scraper = ECourtsScraper(verbose=False)
    case_info = scraper.search_case(params, target_date=target_date)

    if case_info and case_info.get('listing_info', {}).get('is_listed'):
        return jsonify(case_info)
    else:
        return jsonify({"message": f"Case not found or not listed for {target_date.isoformat()}"}), 404

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)