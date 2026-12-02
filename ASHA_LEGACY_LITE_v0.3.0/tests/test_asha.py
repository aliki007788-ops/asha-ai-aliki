# -*- coding: utf-8 -*-
import json
import os
import tempfile
import unittest

from asha_core.storage import Store
from asha_core.skills import (
    safe_calculate, safe_workspace_path, read_text_file, write_text_file,
    word_count, extractive_summary, analyze_csv_text, validate_json_text
)
from asha_core.engine import create_engine, OfflineCoreEngine
from asha_core.app import AshaApp


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.mkdtemp(prefix="asha-test-")
        self.store = Store(os.path.join(self.temp, "test.sqlite3"))

    def test_session_lifecycle(self):
        sid = self.store.start_session()
        self.assertTrue(self.store.session_active(sid))
        self.assertTrue(self.store.touch_session(sid))
        self.store.add_message(sid, "user", "سلام")
        self.assertEqual(self.store.get_history(sid)[0]["content"], "سلام")
        self.assertTrue(self.store.clear_session(sid))
        self.assertFalse(self.store.session_active(sid))

    def test_memory_requires_consent(self):
        with self.assertRaises(PermissionError):
            self.store.remember("نکته مهم")

    def test_memory_consent_and_search(self):
        self.store.grant_memory_consent(30)
        mid = self.store.remember("ترجیحات نوشتاری فارسی")
        rows = self.store.search_memories("ترجیحات")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["memory_id"], mid)

    def test_revoked_consent_blocks_retrieval(self):
        self.store.grant_memory_consent(30)
        self.store.remember("یادداشت آزمایشی")
        self.store.revoke_memory_consent(delete_items=False)
        self.assertEqual(self.store.search_memories("یادداشت"), [])

    def test_revoked_consent_delete_removes_records(self):
        self.store.grant_memory_consent(30)
        self.store.remember("یادداشت برای حذف")
        self.store.revoke_memory_consent(delete_items=True)
        self.assertEqual(self.store.search_memories("یادداشت"), [])

    def test_delete_removes_records_from_previously_revoked_consents(self):
        self.store.grant_memory_consent(30)
        self.store.remember("رکورد قدیمی برای حذف")
        self.store.revoke_memory_consent(delete_items=False)
        self.store.grant_memory_consent(30)
        self.store.remember("رکورد جدید")
        self.store.revoke_memory_consent(delete_items=True)
        self.assertEqual(self.store.search_memories("رکورد"), [])


    def test_memory_search_treats_like_wildcards_literally(self):
        self.store.grant_memory_consent(30)
        self.store.remember("exact 100% memory")
        self.store.remember("another memory")
        results = self.store.search_memories("%")
        self.assertEqual(len(results), 1)
        self.assertIn("100%", results[0]["content"])

    def test_forget(self):
        self.store.grant_memory_consent(30)
        mid = self.store.remember("حذف فوری")
        self.assertTrue(self.store.forget(mid))
        self.assertFalse(self.store.forget(mid))

    def test_learning_example_is_explicit_and_deletable(self):
        eid = self.store.save_learning_example("سلام", "سلام، خوش آمدید")
        self.assertEqual(len(self.store.list_learning_examples()), 1)
        self.assertTrue(self.store.delete_learning_example(eid))
        self.assertEqual(self.store.list_learning_examples(), [])


class SkillTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.mkdtemp(prefix="asha-workspace-")

    def test_safe_calculator(self):
        self.assertEqual(safe_calculate("12*(4+2)"), 72)
        with self.assertRaises(ValueError):
            safe_calculate("__import__('os').system('whoami')")
        with self.assertRaises(ValueError):
            safe_calculate("1/0")
        with self.assertRaises(ValueError):
            safe_calculate("2**100")

    def test_path_traversal_rejected(self):
        with self.assertRaises(ValueError):
            safe_workspace_path(self.temp, "../secret.txt")
        with self.assertRaises(ValueError):
            safe_workspace_path(self.temp, "..\\secret.txt")
        with self.assertRaises(ValueError):
            safe_workspace_path(self.temp, os.path.abspath("secret.txt"))

    def test_workspace_write_read(self):
        write_text_file(self.temp, "notes.txt", "سلام آشا")
        self.assertEqual(read_text_file(self.temp, "notes.txt"), "سلام آشا")

    def test_workspace_rejects_executable_extension(self):
        with self.assertRaises(ValueError):
            safe_workspace_path(self.temp, "bad.py")

    def test_word_count(self):
        got = word_count("سلام دنیا\nآشا")
        self.assertEqual(got["words"], 3)
        self.assertEqual(got["lines"], 2)

    def test_extractive_summary(self):
        text = "اول. دوم. سوم. چهارم. پنجم. ششم."
        summary = extractive_summary(text, 3)
        self.assertTrue(summary)
        self.assertLessEqual(len(summary.splitlines()), 3)

    def test_csv_analysis(self):
        result = analyze_csv_text("name,amount\na,10\nb,20\nc,30")
        self.assertEqual(result["rows"], 3)
        self.assertEqual(result["numeric_columns"][0]["sum"], 60.0)

    def test_json_validation(self):
        self.assertTrue(validate_json_text('{"a":1}')["valid"])
        with self.assertRaises(ValueError):
            validate_json_text("{bad json}")


class EngineAndAppTests(unittest.TestCase):
    def test_default_engine_is_honest_offline(self):
        engine = create_engine({"engine": "offline"})
        self.assertIsInstance(engine, OfflineCoreEngine)
        self.assertFalse(engine.is_language_model)

    def test_session_resumes_after_app_restart(self):
        temp = tempfile.mkdtemp(prefix="asha-resume-")
        first = AshaApp(temp)
        sid = first.session_id
        first.store.add_message(sid, "user", "یادآوری جلسه")
        first.close()
        second = AshaApp(temp)
        try:
            self.assertEqual(second.session_id, sid)
            history = second.store.get_history(second.session_id)
            self.assertEqual(history[-1]["content"], "یادآوری جلسه")
        finally:
            second.close()

    def test_local_engine_rejects_external_endpoint(self):
        with self.assertRaises(ValueError):
            create_engine({"engine": "local_openai", "endpoint": "https://example.com/v1/chat/completions", "model": "x"})

    def test_app_routes_commands(self):
        temp = tempfile.mkdtemp(prefix="asha-app-")
        app = AshaApp(temp)
        try:
            self.assertEqual(app.process("/calc 3*7"), "21")
            self.assertIn("ماشین‌حساب", app.process("/skills"))
            self.assertIn("offline-core", app.process("/status"))
            self.assertEqual(app.process("حساب کن ۲ + ۳"), "5")
            self.assertIn("حساب کن", app.process("/help"))
        finally:
            app.close()


if __name__ == "__main__":
    unittest.main()
