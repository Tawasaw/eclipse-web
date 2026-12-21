from html.parser import HTMLParser
import re


class Tables(HTMLParser):
    """Read table cells, including NorCal's malformed closing TD tags."""

    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.tables = []
        self.table = None
        self.row = None
        self.cell = None
        self.feed(html)

    def finish_cell(self):
        if self.cell is not None and self.row is not None:
            self.row.append(re.sub(r"\s+", " ", "".join(self.cell)).strip())
        self.cell = None

    def finish_row(self):
        self.finish_cell()
        if self.row is not None and self.table is not None:
            self.table.append(self.row)
        self.row = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.table = []
        elif tag == "tr" and self.table is not None:
            self.finish_row()
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.finish_cell()
            self.cell = []
        elif tag == "br" and self.cell is not None:
            self.cell.append(" ")

    def handle_endtag(self, tag):
        if tag in ("td", "th"):
            self.finish_cell()
        elif tag == "tr":
            self.finish_row()
        elif tag == "table" and self.table is not None:
            self.finish_row()
            self.tables.append(self.table)
            self.table = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)
