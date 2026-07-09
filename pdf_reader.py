import fitz  # PyMuPDF

file_path = "../uploads/manoj resume.pdf"

doc = fitz.open(file_path)

text = ""

for page in doc:
    text += page.get_text()

print(text)