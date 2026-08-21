from image_extraction.process_image import extract_data
import os

invoices_dir = "invoices"
filenames = os.listdir(invoices_dir)
files_data = []
for file in filenames:
    filetype = file.split('.')[-1]
    filename = invoices_dir+'/'+file
    data = extract_data(filename, filetype)
    files_data.append(data)

print(f"Extracted Data for {len(files_data)} items")