import os
from dotenv import load_dotenv
from PIL import Image
load_dotenv()
def convert_date_format(date):
    year, month, day = date.split('-')
    return month + day + year


def use_tesseract_ocr(image_path, include_metadata=False):
    import pytesseract
    from pytesseract import Output
    pytesseract.pytesseract.tesseract_cmd = os.getenv('TESSERACT_PATH')
    image = Image.open(image_path)
    extracted_text = pytesseract.image_to_string(image) if not include_metadata else pytesseract.image_to_data(image, output_type=Output.DICT)
    
    return extracted_text

def get_word_coords(image_path, search_word):
    import pytesseract
    from pytesseract import Output
    pytesseract.pytesseract.tesseract_cmd = os.getenv('TESSERACT_PATH')
    image = Image.open(image_path)
    extracted_data = pytesseract.image_to_data(image, output_type=Output.DICT)
    found_word = [
        {
            'word': extracted_data['text'][i],
            'x': extracted_data['left'][i],
            'y': extracted_data['top'][i],
            'w': extracted_data['width'][i],
            'h': extracted_data['height'][i]
        }
     for i in range(len(extracted_data['text'])) if int(extracted_data['conf'][i]) > 0 and extracted_data['text'][i].strip() == search_word]
    if found_word:
        return found_word[0]

def get_top_left_quarter(image_path, output_path):
    img = Image.open(image_path)
    w, h = img.size
    crop_box = (0, 0, w // 2, h // 2)
    top_left = img.crop(crop_box)
    top_left.save(output_path)

def check_addresses(table_data, file):
    from models import MatchResult
    print("Length of addresses: " + str(len(table_data['addresses'])))
    if len(table_data['addresses']) == 0:
        return MatchResult.NO_MATCH
    if len(table_data['addresses']) > 1:
        return MatchResult.NEEDS_MANUAL_REVIEW
    else:
        address = table_data['addresses'][0]
        if address['first_name'] == file['customer']['contact_first_name'] and address['last_name'] == file['customer']['contact_last_name'] and address['zipcode'] == file['billing_address']['zipcode'] and address['city'] == file['billing_address']['city']:
            return MatchResult.MATCH
        else:
            return MatchResult.NEEDS_MANUAL_REVIEW

def flag_for_manual_review(relevant_fields: list, extracted_data: dict, reason: str):
    import json
    file_path = "manual_review.jsonl"
    manual_review_item = {
        "extracted_invoice_data": extracted_data,
        "relevant_fields": relevant_fields,
        "reason": reason
    }
    with open(file_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(manual_review_item) + "\n")

# get_top_left_quarter(r"C:\Users\yusse\Documents\tjm-task\screenshot.png", r"C:\Users\yusse\Documents\tjm-task\screenshot_top_left.png")
# print(use_tesseract_ocr(r"C:\Users\yusse\Documents\tjm-task\screenshots\screenshot.png", True))
