Fakturama Image-to-Data Extraction
===================================

### An automated workflow for extracting data from invoice documents

This project is a workflow for extracting data from invoice documents (PDFs, PNGs, JPEGs, etc.). Starting by extracting the structured data from the unstructured invoice image using Gemini LLM. Then, navigating the Fakturama Windows application to enter the data into the program using the `pywinauto` python module that uses the Microsoft UIA Framework. 

## Features
- Create New Order
- Search Addresses for Matching Order Address
- Create New Debtor
- Search Payment Methods for Matching Payment Method
- Create New Payment Method

## Project Structure
The project is structured as follows:

- **main.py**: The main entry point for the project.
- **perform_actions**: This directory contains the code for performing the actions on the Fakturama application.
- **check_with_llm**: This directory contains the code for checking Fakturama screenshots with LLM.
- **image_extraction**: This directory contains the code for extracting the data from the invoice image.
- **utils**: This directory contains utility functions for the project.
- branch_handling.py: This file contains the code for handling the addresses and payment methods.
- **parsed_invoices.json**: This file contains a sample of the parsed invoice data after parsing.
## Setup

The project is a poetry project, so you can install it using poetry:

```bash
poetry install -no--root
```

**Environment Variables Setup**
```bash
# you must create a .env file in the root directory of the project
GEMINI_API_KEY=your_api_key_here # can be free tier
TESSERACT_PATH=path_to_tesseract_exe # tesseract.exe installer url: https://github.com/tesseract-ocr/tesseract/releases/download/5.5.3/tesseract-ocr-w64-setup-5.5.3.20260724.exe
FAKTURAMA_PATH=path_to_fakturama_exe # add the path to the Fakturama.exe file
```

There must be an `invoices` directory in the root directory of the project, containing the invoices to be processed. (this is already included in the repository)

To run the project, you can use the following command:

```bash
poetry run python main.py
# The program will automatically open the Fakturama application, so it needs to be closed before running.
```

## Post-Implementation Brief
I was able to complete the first two sections of the project, unfortunately due to time difficulties, I was not able to complete the rest.

**OCR and LLM Usage:**
Concerning Fakturama interactions, the only parts that needed OCR or LLM usage were the sections involving tables, namely the addresses selection window, and the product search window (I have not implemented product search but it is likely that it will need to be done using OCR).

The OCR and LLM output was consistent, so there was no need to use multimodal LLMs as a second fallback as mentioned in the design document.

**Difficulties:**
For these sections, the data inside the tables was not shown in the UIA tree so I had to use other methods to extract the data.
- **Address Selection:**  I maximized the selection window, took a screenshot, used OCR to extract the text, and then used LLM to classify the messy fields provided in the text into the correct fields for matching with the invoice data. When it came to selecting the matched address, there was no way to do it using the UIA tree, so I had to use OCR to extract the coordinates of a field in the row (I used first name), and click on those coordinates to select the address, then click on the "OK" button to confirm the selection.
- **Payment Method Selection**, I set focus on the table's pane, then used keyboard inputs to to copy the content in the table and retrieve it from the clipboard.

**Additional Note:**
When saving a new payment method, it does not appear in the combobox of the debtor. I had to save the debtor window, close it, save the payment method, then reopen the debtor window and select the new payment method.
I reopened the same debtor by saving their `Customer ID` and then searching for it in the debtors tab and clicking on it using the same OCR methods described above.

### Written Question: "If you had 3 more hours, what would you do for this task?"
If I had three more hours, I would proceed with item #3, adding products. While filling the forms is trivial, it seems the most challenging parts are the ones involving tables, since they are not exposed to the UIA tree so I will discuss those in more detail.

Since the product search window does not expose the data inside it to the UIA tree, I would:
- Maximize the window, and crop only the top left of it to remove unnecessary parts of the window to ensure the data is clearest for OCR. This does not crop out any of the data since we are searching for a single product (using SKU) so we only need the first row of the table.
- If 1 row is found, use the OCR from the screenshot (an uncropped version) to calculate the bounding box of the SKU or another field value we are sure to be in the row and use that to click on the product row and click "OK".

For VAT selection, we will probably encounter the same issue since it is in a table. The solution here is to enter the search query in the field, then focus on the table pane, and copy the highlighted table info.

For creating new products in the items table, if the table fields are not visible to the UIA tree, then we can use OCR. We can navigate either by finding the coordinates of one of the fields (e.g. Qty.) and adding a small offset to the y coordinate to find the row itself. Same for the x coordinate to navigate the fields. Once we figure out the exact length and width of a cell in the table we can navigate easily to each cell and then later to the second or third product row if needed. Alternatively, we can deduce only the first column, then navigate through the row using `TAB` keyboard inputs.








---
Created by [Youssef Tarek](https://github.com/youssef1241)
