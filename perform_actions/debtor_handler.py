from pywinauto.application import Application
from time import sleep
def create_new_address(data):
    app_start = Application(backend="uia")
    app = app_start.connect(title_re=r".*Fakturama.*", timeout=20)
    main_window = app.window(title_re=r".*Fakturama.*")
    new_contact = main_window.child_window(title="New Contact", control_type="Text")
    new_contact.click_input()
    new_contact.wait("exists visible ready", timeout=10)

    custid = main_window.child_window(title="Customer ID", control_type="Edit").get_value()

    company_field = main_window.child_window(title="Company", control_type="Edit").wrapper_object()
    company_field.type_keys(data['customer']['company_name'], with_spaces=True)

    name_fields = main_window.child_window(title="New Debtor", control_type="Pane").descendants(control_type="Edit")
    first_name_field = name_fields[3]
    last_name_field = name_fields[4]

    first_name_field.type_keys(data['customer']['contact_first_name'], with_spaces=True)
    last_name_field.type_keys(data['customer']['contact_last_name'], with_spaces=True)

    if data['customer']['contact_salutation'] != "" and data['customer']['contact_salutation'] != 'null':
        salutation_combobox = main_window.child_window(title="New Debtor", control_type="Pane").descendants(control_type="ComboBox")[1]
        try:
            salutation_combobox.select(data['customer']['contact_salutation'])
        except IndexError as e:
            print(e)

    main_window.child_window(title="Street", control_type="Edit").type_keys(data['billing_address']['street'], with_spaces=True)
    try:
        main_window.child_window(title="Country", control_type="ComboBox").select(data['billing_address']['country'])
    except IndexError as e:
        print(e)

    edit_fields = main_window.child_window(title="Main address", control_type="Tab").descendants(control_type="Edit")
    zipcode_field = edit_fields[8]
    city_field = edit_fields[9]

    zipcode_field.type_keys(data['billing_address']['zipcode'], with_spaces=True)
    city_field.type_keys(data['billing_address']['city'], with_spaces=True)

    main_window.child_window(title="E-Mail", control_type="Edit").type_keys(data['customer']['email'], with_spaces=True)
    main_window.child_window(title="Telephone", control_type="Edit").set_edit_text(data['customer']['phone'])

    if data['billing_address']['additional_name'] != "":
        main_window.child_window(title="additional name", control_type="Edit").type_keys(data['billing_address']['additional_name'], with_spaces=True)
    if data['billing_address']['address_specification'] != "":
        main_window.child_window(title="Address specification", control_type="Edit").type_keys(data['billing_address']['address_specification'], with_spaces=True)
    if data['billing_address']['district'] != "":
        main_window.child_window(title="district", control_type="Edit").type_keys(data['billing_address']['district'], with_spaces=True)

    billing_address = data['billing_address']
    delivery_address = data['delivery_address']

    addresses_identical = all(
        billing_address.get(key) == delivery_address.get(key)
        for key in set(billing_address.keys()).union(set(delivery_address.keys()))
    )

    address_type = main_window.child_window(title="Main address", control_type="Tab").descendants(control_type="Button")[2]
    address_type.click_input()
    sleep(1)
    invoice_address = main_window.child_window(title="Invoice address", control_type="CheckBox")
    invoice_address.toggle()
    if addresses_identical:
        delivery_address = main_window.child_window(title="Delivery address", control_type="CheckBox")
        delivery_address.toggle()

    main_window.child_window(title="Miscellaneous", control_type="TabItem").wrapper_object().click_input()

    main_window.child_window(title="Alias name", control_type="Edit").type_keys(data['customer']['customer_alias'], with_spaces=True)
    discount_field = main_window.child_window(title="Discount", control_type="Edit")
    discount_field.type_keys("{HOME}")
    discount_field.type_keys('0')

    main_window.child_window(title="Net or Gross", control_type="ComboBox").select("Net")
    return custid


def check_payment_method(data):
    app_start = Application(backend="uia")
    app = app_start.connect(title_re=r".*Fakturama.*", timeout=20)
    main_window = app.window(title_re=r".*Fakturama.*")

    payment_method = main_window.child_window(title="Payment", control_type="ComboBox")
    payment_method.expand()
    sleep(0.3)
    top = payment_method.top_level_parent()
    items = [d.window_text() for d in top.descendants(control_type="ListItem")]
    items = [item.lower() for item in items]
    if data['payment']['payment_method'].lower() in items:
        payment_method.select(data['payment']['payment_method'])
        payment_method.collapse()    
        return True
    payment_method.collapse()

    return False
        
def select_payment_method(data):
    app_start = Application(backend="uia")
    app = app_start.connect(title_re=r".*Fakturama.*", timeout=20)
    main_window = app.window(title_re=r".*Fakturama.*")

    payment_method = main_window.child_window(title="Payment", control_type="ComboBox")
    payment_method.select(data['payment']['payment_method'])
