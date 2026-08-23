import json
from image_extraction.process_image import extract_data
import os
from branch_handling import *
from utils import convert_date_format, check_addresses
from dotenv import load_dotenv
load_dotenv()
USE_CACHE = os.getenv("USE_CACHE")
screenshot_path = "screenshots/select_address.png"
if not USE_CACHE:
    invoices_dir = "invoices"
    filenames = os.listdir(invoices_dir)
    files_data = []
    for file in filenames:
        filetype = file.split('.')[-1]
        filename = invoices_dir+'/'+file
        data = extract_data(filename, filetype)
        files_data.append(data)
    print(f"Extracted Data for {len(files_data)} items")
else:
    print(f"Loading Cached Data...")
    with open("parsed_invoices.json", 'r') as file:
        files_data = json.load(file)
for file in files_data:
    processed_date = convert_date_format(file['order_date'])
    open_order(processed_date, file['external_reference'])
    table_data = check_debtor(file['customer']['company_name'], screenshot_path)
    address_action = check_addresses(table_data, file)
    print("Address Action: " + str(address_action))
    error = handle_addresses(table_data, address_action, file)
    if error:
        print("Error in address handling, flagged for manual review")
        continue
    # for invoice in file['line_items']:

