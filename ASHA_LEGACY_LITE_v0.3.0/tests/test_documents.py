# -*- coding: utf-8 -*-
import json
import os
import tempfile
import unittest
import zipfile

from asha_core.documents import (
    import_user_file, workspace_file_path, read_docx, write_docx,
    read_xlsx, write_xlsx, read_document, document_to_text
)
from asha_core.app import AshaApp


class DocumentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.mkdtemp(prefix="asha-doc-test-")
        self.workspace = os.path.join(self.temp, "workspace")
        os.makedirs(self.workspace)

    def test_docx_round_trip_persian_text(self):
        path = os.path.join(self.workspace, "persian.docx")
        source = "گزارش آشا\nخط دوم با نیم‌فاصله\nعدد: ۱۲۳"
        write_docx(path, source)
        self.assertEqual(read_docx(path), source)

    def test_xlsx_round_trip(self):
        path = os.path.join(self.workspace, "data.xlsx")
        rows = [["نام", "مبلغ", "فعال"], ["آلفا", 125, True], ["بتا", 99.5, False]]
        write_xlsx(path, rows, sheet_name="گزارش")
        got = read_xlsx(path)
        self.assertEqual(got["sheet"], "گزارش")
        self.assertEqual(got["rows"], [["نام", "مبلغ", "فعال"], ["آلفا", "125", "TRUE"], ["بتا", "99.5", "FALSE"]])


    def test_docx_rejects_invalid_xml_control_character(self):
        path = os.path.join(self.workspace, "control.docx")
        with self.assertRaises(ValueError):
            write_docx(path, "bad\x01text")

    def test_xlsx_rejects_invalid_xml_control_character(self):
        path = os.path.join(self.workspace, "control.xlsx")
        with self.assertRaises(ValueError):
            write_xlsx(path, [["bad\x01text"]])

    def test_xlsx_rejects_invalid_sheet_name(self):
        path = os.path.join(self.workspace, "bad.xlsx")
        with self.assertRaises(ValueError):
            write_xlsx(path, [["x"]], sheet_name="bad/name")

    def test_xlsx_rejects_too_many_cells(self):
        path = os.path.join(self.workspace, "large.xlsx")
        with self.assertRaises(ValueError):
            write_xlsx(path, [["x"] * 50100])

    def test_docx_reader_rejects_bad_zip(self):
        path = os.path.join(self.workspace, "bad.docx")
        with open(path, "wb") as handle:
            handle.write(b"not a zip")
        with self.assertRaises(ValueError):
            read_docx(path)

    def test_import_user_file_and_reject_executable(self):
        src = os.path.join(self.temp, "notes.txt")
        with open(src, "w", encoding="utf-8") as handle:
            handle.write("سلام")
        name = import_user_file(src, self.workspace)
        self.assertEqual(name, "notes.txt")
        self.assertEqual(read_document(os.path.join(self.workspace, name))["text"], "سلام")
        exe = os.path.join(self.temp, "bad.exe")
        with open(exe, "wb") as handle:
            handle.write(b"MZ")
        with self.assertRaises(ValueError):
            import_user_file(exe, self.workspace)

    def test_workspace_doc_path_traversal_rejected(self):
        with self.assertRaises(ValueError):
            workspace_file_path(self.workspace, "../escape.docx")

    def test_document_api_xlsx_to_text(self):
        path = os.path.join(self.workspace, "table.xlsx")
        write_xlsx(path, [["a", "b"], [1, 2]])
        value = read_document(path)
        text = document_to_text(value)
        self.assertIn("a | b", text)
        self.assertIn("1 | 2", text)

    def test_app_export_commands(self):
        app = AshaApp(self.temp)
        try:
            result = app.process("/export-docx out.docx | گزارش تست")
            self.assertIn("ساخته شد", result)
            self.assertEqual(read_docx(os.path.join(self.workspace, "out.docx")), "گزارش تست")
            result = app.process('/export-xlsx out.xlsx | [["نام","مبلغ"],["الف",120]]')
            self.assertIn("ساخته شد", result)
            self.assertEqual(read_xlsx(os.path.join(self.workspace, "out.xlsx"))["rows"][1], ["الف", "120"])
        finally:
            app.close()

    def test_natural_language_calculation(self):
        app = AshaApp(self.temp)
        try:
            self.assertEqual(app.process("حساب کن ۱۲ × ۳"), "36")
        finally:
            app.close()

    def test_consent_off_is_not_misread_as_grant(self):
        app = AshaApp(self.temp)
        try:
            app.store.grant_memory_consent(30)
            response = app.process("/consent-off")
            self.assertIn("لغو شدند", response)
            self.assertIsNone(app.store.active_consent())
        finally:
            app.close()

    def test_consent_off_delete_removes_existing_memory(self):
        app = AshaApp(self.temp)
        try:
            app.store.grant_memory_consent(30)
            app.store.remember("secret-ish test memory")
            response = app.process("/consent-off-delete")
            self.assertIn("حذف شدند", response)
            self.assertEqual(app.store.search_memories("secret-ish"), [])
        finally:
            app.close()


if __name__ == "__main__":
    unittest.main()
