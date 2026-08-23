from time import sleep
from pywinauto.application import Application
import pyautogui
from utils import get_top_left_quarter, get_word_coords, use_tesseract_ocr
from check_with_llm.llm_matching import match_with_llm
from dotenv import load_dotenv
load_dotenv()
import os

FAKTURAMA_PATH = os.getenv("FAKTURAMA_PATH")
def open_order(date, cust_ref):
    app_start = Application(backend="uia").start(FAKTURAMA_PATH)
    app = app_start.connect(title_re=r".*Fakturama.*", timeout=20)
    main_window = app.window(title_re=r".*Fakturama.*")

    new_order_button = main_window.child_window(title="Create: New Order", control_type="Button").wrapper_object()
    new_order_button.click_input()

    date_label = main_window.child_window(title="Date", control_type="Text").wrapper_object()
    date_rect = date_label.rectangle()
    edits = main_window.descendants(control_type="Edit")
    date_field = min(edits,key=lambda e: abs(e.rectangle().top - date_rect.top) + abs(e.rectangle().left - date_rect.right))
    date_field.type_keys("{HOME}")
    date_field.type_keys(date)

    cust_ref_field = main_window.child_window(title="Cust.Ref.", control_type="Edit")
    cust_ref_field.click_input()
    cust_ref_field.type_keys(cust_ref, with_spaces=True)

    profit_dropdown = main_window.child_window(title="Date", control_type="Text").parent().descendants(control_type="ComboBox")[0]
    profit_dropdown.select("Net")

def check_debtor(company_name, screenshot_path):
    cropped_screenshot_path = "screenshots/select_address_top_left.png"
    app_start = Application(backend="uia")
    app = app_start.connect(title_re=r".*Fakturama.*", timeout=20)
    main_window = app.window(title_re=r".*Fakturama.*")

    check_addresses_button = main_window.child_window(title="Addresses", control_type="Text").parent().descendants(control_type="Image")[0]
    check_addresses_button.click_input()
    sleep(0.3)
    maximize_button = main_window.child_window(title="Select the address", control_type="Window").descendants(title="Maximize", control_type="Button")[0]
    maximize_button.click_input()
    sleep(0.3)
    searchbar = main_window.child_window(title="Select the address", control_type="Window").descendants(control_type="Edit")[0]
    searchbar.type_keys(company_name, with_spaces=True)

    screenshot = pyautogui.screenshot()
    screenshot.save(screenshot_path)
    get_top_left_quarter(screenshot_path, cropped_screenshot_path)
    extracted_text = use_tesseract_ocr(cropped_screenshot_path)
    llm_response = match_with_llm(extracted_text)

    ok_button = main_window.child_window(title="OK", control_type="Button").wrapper_object()
    ok_button.click_input()

    return llm_response

def select_address(first_name, company_name, screenshot_path):
    from pywinauto.mouse import click

    app_start = Application(backend="uia")
    app = app_start.connect(title_re=r".*Fakturama.*", timeout=20)
    main_window = app.window(title_re=r".*Fakturama.*")

    check_addresses_button = main_window.child_window(title="Addresses", control_type="Text").parent().descendants(control_type="Image")[0]
    check_addresses_button.click_input()
    sleep(1)
    maximize_button = main_window.child_window(title="Select the address", control_type="Window").descendants(title="Maximize", control_type="Button")[0]
    maximize_button.click_input()
    sleep(1)

    searchbar = main_window.child_window(title="Select the address", control_type="Window").descendants(control_type="Edit")[0]
    searchbar.type_keys(company_name, with_spaces=True)

    coords = get_word_coords(screenshot_path, first_name)
    x = coords['x'] + coords['w'] // 2
    y = coords['y'] + coords['h'] // 2
    click(coords=(x, y))

    ok_button = main_window.child_window(title="OK", control_type="Button").wrapper_object()
    ok_button.click_input()

def confirm_address(data):
    from copy import deepcopy
    app_start = Application(backend="uia")
    app = app_start.connect(title_re=r".*Fakturama.*", timeout=20)
    main_window = app.window(title_re=r".*Fakturama.*")
    addresses_text_area = main_window.child_window(title="Invoice address", control_type="Tab").descendants(control_type="Edit")[0]
    source_address = [
        data['customer']['company_name'],
        data['customer']['contact_first_name'] + ' ' + data['customer']['contact_last_name'],
        data['billing_address']['street'],
        data['billing_address']['country'],
    ]
    invoice_address = addresses_text_area.get_value().split('\r\n')
    original_address = deepcopy(invoice_address)
    zipcode_city = invoice_address[-2].split(' ')
    zipcode, city = zipcode_city[0], zipcode_city[1] if len(zipcode_city) > 1 else ("", "")
    zipcode = zipcode.split('-')[-1]
    invoice_address.remove(invoice_address[-2])
    address_matches = True
    for i in range(len(source_address)):
        if source_address[i].lower() != invoice_address[i].lower():
            address_matches = False
    if city.lower() != data['billing_address']['city'].lower() or zipcode.lower() != data['billing_address']['zipcode'].lower():
        address_matches = False
    return address_matches, original_address

def update_order_debtor(data, screenshot_path):
    from pywinauto.mouse import click
    app_start = Application(backend="uia")
    app = app_start.connect(title_re=r".*Fakturama.*", timeout=20)
    main_window = app.window(title_re=r".*Fakturama.*")

    main_window.child_window(title="*New Order", control_type="TabItem").click_input()
    main_window.child_window(title="Addresses", control_type="Text").parent().descendants(control_type="Image")[0].click_input()

    main_window.child_window(title="Select the address", control_type="Window").descendants(title="Maximize", control_type="Button")[0].click_input()

    searchbar = main_window.child_window(title="Select the address", control_type="Window").descendants(control_type="Edit")[0]
    searchbar.type_keys(data['customer']['company_name'], with_spaces=True)

    screenshot = pyautogui.screenshot()
    screenshot.save(screenshot_path)
    coords = get_word_coords(screenshot_path, data['customer']['contact_first_name'])
    y = coords['y'] + coords['h'] // 2
    x = coords['x'] + coords['w'] // 2 
    click(coords=(x, y))

    ok_button = main_window.child_window(title="OK", control_type="Button").wrapper_object()
    ok_button.click_input()

