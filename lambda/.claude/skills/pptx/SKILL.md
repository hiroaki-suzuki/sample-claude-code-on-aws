---
description: Generate PowerPoint (.pptx) files using python-pptx. Use when asked to create presentations, slide decks, or pitch materials.
allowed-tools: Bash(python3 *)
---

# PowerPoint (pptx) Generation Skill

You can create PowerPoint files using the `python-pptx` library which is pre-installed.

## Basic Usage

```python
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

prs = Presentation()

# Slide size (default: 10x7.5 inches / standard 4:3)
# For 16:9 widescreen:
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

slide_layout = prs.slide_layouts[0]  # Title Slide
slide = prs.slides.add_slide(slide_layout)
slide.shapes.title.text = "Presentation Title"
slide.placeholders[1].text = "Subtitle text"

prs.save("output.pptx")
```

## Slide Layouts

```python
# Common built-in layouts (index depends on template):
# 0: Title Slide
# 1: Title and Content
# 2: Section Header
# 3: Two Content
# 4: Comparison
# 5: Title Only
# 6: Blank

slide_layout = prs.slide_layouts[6]  # Blank
slide = prs.slides.add_slide(slide_layout)
```

## Text Boxes & Formatting

```python
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN

txBox = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(8), Inches(2))
tf = txBox.text_frame
tf.word_wrap = True

p = tf.paragraphs[0]
p.text = "Hello World"
p.font.size = Pt(28)
p.font.bold = True
p.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
p.alignment = PP_ALIGN.CENTER

# Add more paragraphs
p2 = tf.add_paragraph()
p2.text = "Second line"
p2.font.size = Pt(18)
p2.space_before = Pt(12)
```

## Shapes

```python
from pptx.enum.shapes import MSO_SHAPE

# Rectangle
shape = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(1), Inches(1), Inches(3), Inches(2)
)
shape.fill.solid()
shape.fill.fore_color.rgb = RGBColor(0x44, 0x72, 0xC4)
shape.line.color.rgb = RGBColor(0x2F, 0x52, 0x8F)
shape.line.width = Pt(1)

# Rounded Rectangle
shape = slide.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1), Inches(1), Inches(3), Inches(1)
)

# Oval / Circle
shape = slide.shapes.add_shape(
    MSO_SHAPE.OVAL, Inches(5), Inches(3), Inches(2), Inches(2)
)

# Arrow
shape = slide.shapes.add_shape(
    MSO_SHAPE.RIGHT_ARROW, Inches(4), Inches(3), Inches(1.5), Inches(0.5)
)

# Text inside shapes
shape.text = "Label"
shape.text_frame.paragraphs[0].font.size = Pt(14)
shape.text_frame.paragraphs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
shape.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
```

## Tables

```python
rows, cols = 4, 3
table_shape = slide.shapes.add_table(rows, cols, Inches(1), Inches(2), Inches(8), Inches(3))
table = table_shape.table

# Set column widths
table.columns[0].width = Inches(3)
table.columns[1].width = Inches(2.5)
table.columns[2].width = Inches(2.5)

# Write cells
table.cell(0, 0).text = "Name"
table.cell(0, 1).text = "Department"
table.cell(0, 2).text = "Role"

# Style header row
for col_idx in range(cols):
    cell = table.cell(0, col_idx)
    cell.fill.solid()
    cell.fill.fore_color.rgb = RGBColor(0x44, 0x72, 0xC4)
    for paragraph in cell.text_frame.paragraphs:
        paragraph.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        paragraph.font.bold = True
        paragraph.font.size = Pt(12)

# Merge cells
table.cell(1, 0).merge(table.cell(2, 0))
```

## Charts

```python
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE

chart_data = CategoryChartData()
chart_data.categories = ["Q1", "Q2", "Q3", "Q4"]
chart_data.add_series("Revenue", (120, 180, 150, 210))
chart_data.add_series("Cost", (80, 90, 85, 95))

chart_frame = slide.shapes.add_chart(
    XL_CHART_TYPE.COLUMN_CLUSTERED,
    Inches(1), Inches(2), Inches(8), Inches(4.5),
    chart_data,
)
chart = chart_frame.chart
chart.has_legend = True
chart.legend.include_in_layout = False

# Pie chart
pie_data = CategoryChartData()
pie_data.categories = ["A", "B", "C"]
pie_data.add_series("Share", (40, 35, 25))
slide.shapes.add_chart(
    XL_CHART_TYPE.PIE, Inches(1), Inches(2), Inches(6), Inches(4.5), pie_data
)
```

## Images

```python
slide.shapes.add_picture("image.png", Inches(1), Inches(1), width=Inches(4))
```

## Slide Background

```python
background = slide.background
fill = background.fill
fill.solid()
fill.fore_color.rgb = RGBColor(0xF5, 0xF5, 0xF5)
```

## Connectors (Lines)

```python
from pptx.enum.shapes import MSO_CONNECTOR_TYPE

connector = slide.shapes.add_connector(
    MSO_CONNECTOR_TYPE.STRAIGHT,
    Inches(2), Inches(3), Inches(6), Inches(3),
)
connector.line.color.rgb = RGBColor(0x00, 0x00, 0x00)
connector.line.width = Pt(2)
```

## Guidelines

- Always write the generated file to the current working directory
- File name should be descriptive and in snake_case (e.g., company_intro.pptx, quarterly_report.pptx)
- Use widescreen (16:9) layout unless specifically requested otherwise
- Apply consistent color themes across all slides
- Keep text concise — slides should be visual, not walls of text
- Use blank layouts and position shapes manually for custom designs
- Add slide numbers when the presentation has 5+ slides
- Use appropriate font sizes: title 28-36pt, body 18-24pt, caption 12-14pt
