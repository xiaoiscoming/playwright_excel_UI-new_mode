from os.path import join
from openpyxl import load_workbook


class OpenpyxlHandler(object):
    def __init__(self, path, file: str, switch_key: bool = False):
        self.path = join(path, file)
        self.filename = file.split('.xlsx')[0] if switch_key else None

    def iter_xlsx_sheet(self):
        wb = load_workbook(self.path, read_only=True)
        for ws in wb.worksheets:
            if ws.sheet_state == "hidden":
                continue
            else:
                yield ws

    def collect_case(self):
        parse_data = {}

        for sheet in self.iter_xlsx_sheet():
            parse_data.update(self.parse_content(self.filename or sheet.title, sheet))

        return parse_data

    def _get_headers_map(self, ws):
        for row_index, row_content in enumerate(
            ws.iter_rows(values_only=True, max_row=1),
        ):
            return list(row_content)

    def _get_contents(self, ws):
        headers = self._get_headers_map(ws)
        content = []

        for row_index, row_content in enumerate(
            ws.iter_rows(values_only=True, min_row=2), start=2,
        ):
            if set(row_content) < {None, ''}:
                continue
            content.append(list(row_content))

        return headers, content

    def parse_content(self, key, ws):
        headers, content = self._get_contents(ws)
        content_dict, testcase_flag, case_name = {}, None, None

        for row in content:
            content_dict.setdefault(key, []).append(dict(zip(headers, row)))

        return content_dict
