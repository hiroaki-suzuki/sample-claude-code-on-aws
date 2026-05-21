---
description: Generate Word (.docx) files using python-docx. Use when asked to create documents, reports, letters, or formatted text files.
allowed-tools: Bash(python3 *)
---

# Word (docx) Generation Skill

You can create Word documents using the `python-docx` library which is pre-installed.

## Basic Usage

```python
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()

doc.add_heading("Document Title", level=0)
doc.add_paragraph("This is body text.")

doc.save("output.docx")
```

## Headings

```python
doc.add_heading("Heading 1", level=1)
doc.add_heading("Heading 2", level=2)
doc.add_heading("Heading 3", level=3)
```

## Paragraph Formatting

```python
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER  # LEFT, CENTER, RIGHT, JUSTIFY
p.paragraph_format.space_before = Pt(6)
p.paragraph_format.space_after = Pt(12)
p.paragraph_format.line_spacing = 1.5
p.paragraph_format.first_line_indent = Cm(1)

# Runs (inline formatting within a paragraph)
run = p.add_run("Bold text")
run.bold = True
run.font.size = Pt(12)
run.font.name = "Arial"
run.font.color.rgb = RGBColor(0x00, 0x00, 0x00)

run2 = p.add_run(" and italic text")
run2.italic = True

run3 = p.add_run(" and underlined")
run3.underline = True
```

## Lists

```python
# Bullet list
doc.add_paragraph("Item 1", style="List Bullet")
doc.add_paragraph("Item 2", style="List Bullet")
doc.add_paragraph("Sub-item", style="List Bullet 2")

# Numbered list
doc.add_paragraph("First", style="List Number")
doc.add_paragraph("Second", style="List Number")
doc.add_paragraph("Sub-item", style="List Number 2")
```

## Tables

```python
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

table = doc.add_table(rows=4, cols=3)
table.style = "Table Grid"

# Header row
headers = ["Name", "Department", "Role"]
for i, text in enumerate(headers):
    cell = table.rows[0].cells[i]
    cell.text = text
    # Header styling
    for paragraph in cell.paragraphs:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in paragraph.runs:
            run.bold = True
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    # Background color
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), "4472C4")
    cell._tc.get_or_add_tcPr().append(shading)

# Data rows
data = [
    ["Tanaka", "Engineering", "Manager"],
    ["Suzuki", "Sales", "Director"],
    ["Sato", "HR", "Staff"],
]
for row_idx, row_data in enumerate(data, start=1):
    for col_idx, value in enumerate(row_data):
        table.rows[row_idx].cells[col_idx].text = value

# Column widths
for cell in table.columns[0].cells:
    cell.width = Inches(2)
```

## Images

```python
doc.add_picture("image.png", width=Inches(4))

# Centered image
from docx.enum.text import WD_ALIGN_PARAGRAPH
last_paragraph = doc.paragraphs[-1]
last_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
```

## Page Setup

```python
from docx.enum.section import WD_ORIENT

section = doc.sections[0]
section.page_width = Cm(21.0)   # A4 width
section.page_height = Cm(29.7)  # A4 height
section.top_margin = Cm(2.54)
section.bottom_margin = Cm(2.54)
section.left_margin = Cm(3.18)
section.right_margin = Cm(3.18)

# Landscape orientation
section.orientation = WD_ORIENT.LANDSCAPE
section.page_width, section.page_height = section.page_height, section.page_width
```

## Page Breaks

```python
doc.add_page_break()
```

## Header & Footer

```python
section = doc.sections[0]

# Header
header = section.header
header.is_linked_to_previous = False
p = header.paragraphs[0]
p.text = "Company Confidential"
p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
p.runs[0].font.size = Pt(9)
p.runs[0].font.color.rgb = RGBColor(0x80, 0x80, 0x80)

# Footer
footer = section.footer
footer.is_linked_to_previous = False
p = footer.paragraphs[0]
p.text = "Page "
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
```

## Table of Contents (placeholder)

```python
# python-docx cannot auto-generate TOC, but you can add a TOC field
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

p = doc.add_paragraph()
run = p.add_run()
fldChar1 = OxmlElement("w:fldChar")
fldChar1.set(qn("w:fldCharType"), "begin")
run._r.append(fldChar1)

run2 = p.add_run()
instrText = OxmlElement("w:instrText")
instrText.set(qn("xml:space"), "preserve")
instrText.text = ' TOC \\o "1-3" \\h \\z \\u '
run2._r.append(instrText)

run3 = p.add_run()
fldChar2 = OxmlElement("w:fldChar")
fldChar2.set(qn("w:fldCharType"), "end")
run3._r.append(fldChar2)
```

## Hyperlinks

```python
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def add_hyperlink(paragraph, text, url):
    part = paragraph.part
    r_id = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    c = OxmlElement("w:color")
    c.set(qn("w:val"), "0563C1")
    rPr.append(c)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rPr.append(u)
    new_run.append(rPr)
    new_run.text = text
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)

p = doc.add_paragraph("Visit: ")
add_hyperlink(p, "Example Site", "https://example.com")
```

## Guidelines

- Always write the generated file to the current working directory
- File name should be descriptive and in snake_case (e.g., meeting_minutes.docx, project_proposal.docx)
- Use A4 page size unless specifically requested otherwise
- Apply consistent styling (fonts, colors) throughout the document
- Use headings hierarchically for proper document structure
- Include appropriate spacing between sections
- Use "Table Grid" style for tables for visible borders
- Keep font choices standard: Arial, Calibri, or Times New Roman
