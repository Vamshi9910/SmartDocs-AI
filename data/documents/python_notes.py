
import os
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

os.makedirs("data/documents", exist_ok=True)

pdf_path = "data/documents/python_notes.pdf"

pdf = SimpleDocTemplate(pdf_path, pagesize=A4)

styles = getSampleStyleSheet()

content = []

notes = [
    ("Python Introduction",
     "Python is a high-level programming language."),

    ("Python Variables",
     "Variables store data. Example: name = 'Vamshi'."),

    ("Python Data Types",
     "Python supports int, float, string, boolean, list, tuple and dictionary."),

    ("Python Functions",
     "Functions are reusable blocks of code created using the def keyword."),

    ("Python Loops",
     "Python supports for loops and while loops."),

    ("Python Lists",
     "Lists store multiple values and are mutable."),

    ("Python Dictionaries",
     "Dictionaries store data in key-value pairs."),

    ("Python OOP",
     "OOP uses classes and objects to organize code.")
]

for heading, description in notes:
    content.append(Paragraph(heading, styles["Heading1"]))
    content.append(Spacer(1, 10))
    content.append(Paragraph(description, styles["BodyText"]))
    content.append(Spacer(1, 20))

pdf.build(content)

print("Python PDF created successfully!")
