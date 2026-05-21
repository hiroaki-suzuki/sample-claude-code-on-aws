---
description: Generate Excel (.xlsx) files using openpyxl. Use when asked to create spreadsheets, reports, or tabular data files.
allowed-tools: Bash(python3 *)
---

# Excel (xlsx) Generation Skill

You can create Excel files using the `openpyxl` library which is pre-installed.

## Basic Usage

```python
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

wb = Workbook()
ws = wb.active
ws.title = "Sheet1"

# Write data
ws["A1"] = "Header"
ws.append(["row", "data", "here"])

# Save
wb.save("output.xlsx")
```

## Styling

```python
header_font = Font(name="Arial", size=12, bold=True, color="FFFFFF")
header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
thin_border = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)

cell = ws["A1"]
cell.font = header_font
cell.fill = header_fill
cell.alignment = Alignment(horizontal="center", vertical="center")
cell.border = thin_border
```

## Column Width & Row Height

```python
ws.column_dimensions["A"].width = 20
ws.row_dimensions[1].height = 30
```

## Merge Cells

```python
ws.merge_cells("A1:D1")
```

## Number Formats

```python
cell.number_format = '#,##0'       # integer with comma
cell.number_format = '#,##0.00'    # decimal
cell.number_format = '0.0%'        # percentage
cell.number_format = 'yyyy-mm-dd'  # date
cell.number_format = '¥#,##0'      # yen currency
```

## Charts

```python
from openpyxl.chart import BarChart, Reference

chart = BarChart()
chart.title = "Sales Data"
data = Reference(ws, min_col=2, min_row=1, max_row=10, max_col=3)
cats = Reference(ws, min_col=1, min_row=2, max_row=10)
chart.add_data(data, titles_from_data=True)
chart.set_categories(cats)
ws.add_chart(chart, "E2")
```

## Conditional Formatting

```python
from openpyxl.formatting.rule import CellIsRule

red_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
ws.conditional_formatting.add(
    "B2:B100",
    CellIsRule(operator="lessThan", formula=["0"], fill=red_fill)
)
```

## Guidelines

- Always write the generated file to the current working directory
- File name should be descriptive and in snake_case (e.g., sales_report.xlsx, employee_list.xlsx)
- Use meaningful sheet names
- Apply header styling for readability
- Auto-fit column widths based on content when possible
- Use appropriate number formats for data types
- Include a title row when applicable
