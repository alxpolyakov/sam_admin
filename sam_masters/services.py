from io import BytesIO

from openpyxl.styles import Font
from openpyxl.utils import get_column_letter
from openpyxl.workbook import Workbook


class XLS:
    def __init__(self, values, type="supplier_order"):
        self.type = type
        self.values = values

    def __get_template(self):
        if self.type == "supplier_order":
            headers = ["Товар", "Количество"]
            cols_width = [50, 10]
        else:
            headers = ["Группа", "Количество"]
            cols_width = [50, 10]
        return headers, cols_width

    def get_file(self, title):
        headers, cols_width = self.__get_template()
        file = BytesIO()
        wb = Workbook()
        ws = wb.active

        # Title
        ws["A1"].value = title
        ws["A1"].font = Font(bold=True, sz=12, name="Arial")
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=5)

        # Header
        for i, value in enumerate(headers):
            col_name = get_column_letter(i + 1)
            ws.column_dimensions[col_name].width = cols_width[i]
            key = f"{col_name}3"
            ws[key].font = Font(bold=True, name="Arial")
            ws[key].value = value

        # Values
        for value in self.values:
            ws.append(value)

        wb.save(file)
        return file.getvalue()

    def get_balance(self, title):
        headers, cols_width = self.__get_template()
        file = BytesIO()
        wb = Workbook()
        ws = wb.active

        # Title
        ws["A1"].value = title
        ws["A1"].font = Font(bold=True, sz=12, name="Arial")
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=5)

        print(self.values)

        # Header
        for i, value in enumerate(headers):
            col_name = get_column_letter(i + 1)
            ws.column_dimensions[col_name].width = cols_width[i]
            key = f"{col_name}3"
            ws[key].font = Font(bold=True, name="Arial")
            ws[key].value = value

        # Values
        for value in self.values:
            ws.append(value)

        wb.save(file)
        return file.getvalue()
