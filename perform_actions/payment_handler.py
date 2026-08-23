from pywinauto.application import Application
from time import sleep
from models import MatchResult
import win32clipboard
from utils import get_word_coords

def search_payment_method(data):
    app_start = Application(backend="uia")
    app = app_start.connect(title_re=r".*Fakturama.*", timeout=20)
    main_window = app.window(title_re=r".*Fakturama.*")

    payment_window = main_window.child_window(title="terms of payment", control_type="Text")
    payment_window.click_input()
    payment_window.wait("exists visible ready", timeout=10)

    payment_query = main_window.child_window(title="terms of payment", control_type="Pane").descendants(control_type="Edit")[0]
    payment_query.click_input()
    payment_query.type_keys(data['payment']['payment_method'], with_spaces=True)
    print("Typed: " + data['payment']['payment_method'])

    table_pane = main_window.child_window(title="terms of payment", control_type="Pane").descendants(control_type="Pane")[5]
    table_pane.set_focus()
    win32clipboard.OpenClipboard()
    win32clipboard.EmptyClipboard()
    win32clipboard.CloseClipboard()
    table_pane.type_keys("^a^c")
    sleep(0.2)
    win32clipboard.OpenClipboard()
    try:
        clipboard_data = win32clipboard.GetClipboardData()
    except TypeError:
        clipboard_data = []
        print("Clipboard data is empty")
        sleep(0.2)
        main_window.child_window(title="OK", control_type="Button").click_input()
    win32clipboard.CloseClipboard()
    if clipboard_data:
        clipboard_data = clipboard_data.split('\t')
        print("Clipboard data: " + str(clipboard_data))
        if len(clipboard_data) > 6:
            return MatchResult.NEEDS_MANUAL_REVIEW
        else:
            if clipboard_data[1].strip().lower() == data['payment']['payment_method'].strip().lower():
                return MatchResult.MATCH
            else:
                return MatchResult.NEEDS_MANUAL_REVIEW
    else:
        return MatchResult.NO_MATCH

def create_new_payment_method(data):
    app_start = Application(backend="uia")
    app = app_start.connect(title_re=r".*Fakturama.*", timeout=20)
    main_window = app.window(title_re=r".*Fakturama.*")

    main_window.child_window(title="Customer ID", control_type="Text").click_input()

    main_window.child_window(title="Save the current contents", control_type="Button").click_input()
    main_window.child_window(title="File", control_type="MenuItem").click_input()
    sleep(0.3)
    main_window.child_window(title="Close	Ctrl+W", control_type="MenuItem").click_input()    

    main_window.child_window(title="Create a new term of payment", control_type="Button").click_input()

    main_window.child_window(title="Name", control_type="Edit").type_keys(data['payment']['payment_method'], with_spaces=True)
    main_window.child_window(title="Description", control_type="Edit").type_keys(data['payment']['payment_method'], with_spaces=True)

    payment_code = main_window.child_window(title="!editorPaymentPaymentcode!", control_type="ComboBox")
    payment_code.expand()
    sleep(0.3)
    payment_map = {
        "bank transfer": "Credit transfer",
        "credit card": "Credit card",
        "sepa direct debit": "SEPA direct debit"
    }
    payment_method = data['payment']['payment_method'].lower()
    if payment_method in payment_map:
        payment_code.select(payment_map[payment_method] + " ")
        payment_code.collapse()

    cash_discount_field = main_window.child_window(title="Cash discount", control_type="Edit")
    net_days_field = main_window.child_window(title="Net Days", control_type="Edit")
    discount_days_field = main_window.child_window(title="Discount Days", control_type="Edit")

    for field in [cash_discount_field, net_days_field, discount_days_field]:
        field.set_focus()
        field.type_keys("^a{BACKSPACE}")
        field.type_keys("0")

    main_window.child_window(title="Save the current contents", control_type="Button").click_input()

def update_payment_method(data, screenshot_path, custid):
    from pywinauto.mouse import double_click
    import pyautogui

    app_start = Application(backend="uia")
    app = app_start.connect(title_re=r".*Fakturama.*", timeout=20)
    main_window = app.window(title_re=r".*Fakturama.*")

    main_window.child_window(title="Debtors", control_type="Text").click_input()
    sleep(0.3)

    search_field = main_window.child_window(title="Debtors", control_type="Pane").descendants(control_type="Edit")[0]
    search_field.click_input()
    search_field.type_keys(custid, with_spaces=True)

    screenshot = pyautogui.screenshot()
    screenshot.save(screenshot_path)
    coords = get_word_coords(screenshot_path, data['billing_address']['zipcode'])

    x = coords['x'] + coords['w'] // 2
    y = coords['y'] + coords['h'] // 2
    double_click(coords=(x, y))

    main_window.child_window(title="Miscellaneous", control_type="TabItem").wrapper_object().click_input()

    payment_method = main_window.child_window(title="Payment", control_type="ComboBox")
    payment_method.expand()
    sleep(0.3)
    top = payment_method.top_level_parent()
    items = [d.window_text() for d in top.descendants(control_type="ListItem")]
    items = [item.lower() for item in items]
    if data['payment']['payment_method'].lower() in items:
        payment_method.select(data['payment']['payment_method'])
    payment_method.collapse()

    main_window.child_window(title="Save the current contents", control_type="Button").click_input()
