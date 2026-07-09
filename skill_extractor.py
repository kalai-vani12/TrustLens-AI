import fitz

file_path = "../uploads/manoj resume.pdf"

doc = fitz.open(file_path)

text = ""

for page in doc:
    text += page.get_text()

skills = [
    "Python",
    "Java",
    "C",
    "C++",
    "HTML",
    "CSS",
    "JavaScript",
    "SQL",
    "Arduino",
    "Raspberry Pi",
    "OpenCV",
    "Machine Learning",
    "AI",
    "PLC",
    "SCADA",
    "MATLAB"
]

print("\nDetected Skills:\n")

found = []

for skill in skills:
    if skill.lower() in text.lower():
        found.append(skill)
        print("✔", skill)

print("\nTotal Skills:", len(found))