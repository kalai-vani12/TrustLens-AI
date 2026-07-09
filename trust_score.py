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

found = []

for skill in skills:
    if skill.lower() in text.lower():
        found.append(skill)

score = len(found) * 5

if score > 100:
    score = 100

print("\n===== TRUSTLENS AI REPORT =====")
print("Skills Found :", len(found))
print("Trust Score  :", score, "/100")
print("\nDetected Skills:")

for skill in found:
    print("✔", skill)