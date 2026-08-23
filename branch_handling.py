from models import MatchResult
from perform_actions.order_handler import *
from perform_actions.debtor_handler import *
from perform_actions.payment_handler import *
from utils import flag_for_manual_review
def handle_addresses(table_data, address_action, file):
    screenshot_path = "screenshots/select_address.png"
    if address_action == MatchResult.MATCH:
        select_address(file['customer']['contact_first_name'], file['customer']['company_name'], screenshot_path)
        address_matches, address_data = confirm_address(file)
        if not address_matches:
            flag_for_manual_review(address_data, file, reason="Address mismatch")
            return True
    elif address_action == MatchResult.NEEDS_MANUAL_REVIEW:
        flag_for_manual_review([table_data], file, reason="Missing/Ambiguous Address")
        return True
    elif address_action == MatchResult.NO_MATCH:
        custid = create_new_address(file)
        error = handle_payment_methods(file, custid)
        if error:
            return True
        update_order_debtor(file, screenshot_path)
        address_matches, address_data = confirm_address(file)
        if not address_matches:
            flag_for_manual_review(address_data, file, reason="Address mismatch")
            return True

def handle_payment_methods(file, custid):
    screenshot_path = "screenshots/choose_debtor.png"
    if not check_payment_method(file):
        payment_action = search_payment_method(file)
        if payment_action == MatchResult.MATCH:
                select_payment_method(file)
        elif payment_action == MatchResult.NEEDS_MANUAL_REVIEW:
                flag_for_manual_review([payment_action.value], file, reason="Ambiguous Payment Method")
                return True
        elif MatchResult.NO_MATCH:
            create_new_payment_method(file)
            update_payment_method(file, screenshot_path, custid)