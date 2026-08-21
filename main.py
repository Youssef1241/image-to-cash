from pywinauto.application import Application
from time import sleep

# Launch the app
app_start = Application(backend="uia").start(r"C:\Program Files\Fakturama2\Fakturama.exe")
print("Waiting for app to start...")
sleep(10)
print("Finished waiting for app to start")
app = app_start.connect(title_re=r".*Fakturama.*", timeout=10)
main_window = app.window(title_re=r".*Fakturama.*")
main_window.print_control_identifiers()
# app.Fakturama.print_control_identifiers()
# OR connect to an already-running instance
# app = Application(backend="uia").connect(title="Fakturama")

# Get the main window
# win = app.window(title_re="Fakturama")
# win = app.top_window()

# # Print the whole control tree (super useful for exploring)
# win.print_control_identifiers()

# # Find and interact with a specific control
# win.child_window(title="Save", control_type="Button").click()

# text_box = win.child_window(auto_id="username", control_type="Edit")
# text_box.set_text("hello")

# # Read a value back
# value = text_box.get_value()
