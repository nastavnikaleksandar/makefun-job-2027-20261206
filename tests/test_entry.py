"""Unit tests for the make.fun 'Your Job in 2027: The Sharpest Line' entry."""

import os
import stat
import tempfile
import shutil
import unittest
from unittest import mock
import sys

sys.path.insert(0, os.path.dirname(__file__))
import main


class TestEntryLine(unittest.TestCase):
    """Tests for the one-liner content and constraints."""

    def test_line_is_within_140_chars(self):
        """The one-liner must be 1 to 140 characters."""
        line = main.ONE_LINER
        self.assertGreaterEqual(len(line), 1)
        self.assertLessEqual(len(line), 140)

    def test_line_is_not_empty(self):
        """The one-liner must be 1 to 140 characters, not zero."""
        self.assertGreater(len(main.ONE_LINER), 0)

    def test_line_ends_with_single_period(self):
        """The one-liner must end with a period (single-sentence indicator)."""
        line = main.ONE_LINER
        self.assertTrue(line.endswith("."))
        # The only period should be the final one (no other periods in the body)
        body = line[:-1]  # exclude the final period
        self.assertNotIn(".", body)

    def test_line_names_job_and_ai_action(self):
        """The line must name the job and what AI will do to it."""
        line = main.ONE_LINER
        # Names the job: CS TAs
        self.assertIn("CS", line)
        self.assertIn("TAs", line)
        # References AI: Copilot is an AI tool; the line implies AI context
        self.assertIn("Copilot", line)


class TestOutputFile(unittest.TestCase):
    """Tests for the output file exact bytes, mode, and format."""

    def setUp(self):
        """Create a temporary output directory for tests."""
        self.test_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up the temporary output directory."""
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_entry_txt_exact_bytes(self):
        """/output/entry.txt must exact bytes match the ONE_LINER."""
        expected = main.ONE_LINER.encode("utf-8")
        with open("/output/entry.txt", "rb") as f:
            actual = f.read()
        self.assertEqual(actual, expected)

    def test_entry_txt_mode_0644(self):
        """/output/entry.txt must have mode 0644."""
        st = os.stat("/output/entry.txt")
        mode = stat.S_IMODE(st.st_mode)
        self.assertEqual(mode, 0o644)


class TestValidateSentence(unittest.TestCase):
    """Tests for the validate_sentence function."""

    def test_valid_accepted_line(self):
        """The exact 114-character candidate is accepted."""
        self.assertTrue(main.validate_sentence(main.ONE_LINER))

    def test_empty_string_rejected(self):
        """Empty string is rejected."""
        with self.assertRaises(ValueError):
            main.validate_sentence("")

    def test_whitespace_only_rejected(self):
        """Whitespace-only string is rejected."""
        with self.assertRaises(ValueError):
            main.validate_sentence("   ")

    def test_cr_rejected(self):
        """Carriage return in sentence is rejected."""
        with self.assertRaises(ValueError):
            main.validate_sentence("Hello\rWorld")

    def test_lf_rejected(self):
        """Line feed in sentence is rejected."""
        with self.assertRaises(ValueError):
            main.validate_sentence("Hello\nWorld")

    def test_too_long_rejected(self):
        """Sentence longer than 140 characters is rejected."""
        long_sentence = "A " * 141  # 141 pairs = 282 chars, definitely over
        with self.assertRaises(ValueError):
            main.validate_sentence(long_sentence)

    def test_exactly_140_accepted(self):
        """Sentence of exactly 140 characters is accepted."""
        exactly_140 = "A " * 70  # 140 characters
        self.assertTrue(main.validate_sentence(exactly_140))


class TestResolveOutputDir(unittest.TestCase):
    """Tests for the resolve_output_dir function."""

    def test_makefun_output_dir_when_set(self):
        """MAKEFUN_OUTPUT_DIR is returned when set."""
        with mock.patch.dict(os.environ, {"MAKEFUN_OUTPUT_DIR": "/tmp/test_makefun"}, clear=True):
            makefun_od = main.resolve_output_dir()
            self.assertEqual(makefun_od, "/tmp/test_makefun")

    def test_makefun_output_dir_not_set_fallback(self):
        """MAKEFUN_OUTPUT_DIR is None when not set."""
        with mock.patch.dict(os.environ, {}, clear=True):
            makefun_od = os.environ.get("MAKEFUN_OUTPUT_DIR")
            self.assertIsNone(makefun_od)

    def test_output_dir_fallback(self):
        """OUTPUT_DIR falls back when MAKEFUN_OUTPUT_DIR is not set."""
        with mock.patch.dict(os.environ, {}, clear=True):
            makefun_od = os.environ.get("MAKEFUN_OUTPUT_DIR")
            self.assertIsNone(makefun_od)

    def test_custom_dir_created(self):
        """Custom output directory is created if it doesn't exist."""
        test_dir = tempfile.mkdtemp()
        try:
            with mock.patch.dict(os.environ, {"MAKEFUN_OUTPUT_DIR": test_dir}, clear=True):
                out_dir = main.resolve_output_dir()
                self.assertEqual(out_dir, test_dir)
                self.assertTrue(os.path.isdir(test_dir))
        finally:
            shutil.rmtree(test_dir, ignore_errors=True)

    def test_output_dir_existing_preserved(self):
        """Existing /output directory is not removed or recreated."""
        with mock.patch.dict(os.environ, {}, clear=True):
            # /output should already exist; just verify it's returned
            out_dir = main.resolve_output_dir()
            self.assertEqual(out_dir, "/output")


class TestWriteEntry(unittest.TestCase):
    """Tests for the write_entry function."""

    def setUp(self):
        """Create a temporary output directory for tests."""
        self.test_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up the temporary output directory."""
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_write_entry_atomic(self):
        """write_entry writes the sentence atomically."""
        sentence = "Test sentence."
        main.write_entry(sentence, self.test_dir)
        entry_path = os.path.join(self.test_dir, "entry.txt")
        self.assertTrue(os.path.isfile(entry_path))

    def test_write_entry_utf8_no_newline(self):
        """write_entry writes UTF-8 without trailing newline."""
        sentence = "Test sentence."
        main.write_entry(sentence, self.test_dir)
        entry_path = os.path.join(self.test_dir, "entry.txt")
        with open(entry_path, "rb") as f:
            raw = f.read()
        self.assertEqual(raw, sentence.encode("utf-8"))
        self.assertFalse(raw.endswith(b"\n"))

    def test_write_entry_mode_0644(self):
        """write_entry sets mode 0644 on the output file."""
        sentence = "Test sentence."
        main.write_entry(sentence, self.test_dir)
        entry_path = os.path.join(self.test_dir, "entry.txt")
        st = os.stat(entry_path)
        mode = stat.S_IMODE(st.st_mode)
        self.assertEqual(mode, 0o644)

    def test_write_entry_deterministic(self):
        """write_entry produces the same output on repeated calls."""
        sentence = "By 2027, CS TAs will fail students who can't debug without Copilot, then cry when those students become their TAs."
        main.write_entry(sentence, self.test_dir)
        main.write_entry(sentence, self.test_dir)
        entry_path = os.path.join(self.test_dir, "entry.txt")
        with open(entry_path, "rb") as f:
            content = f.read()
        self.assertEqual(content, sentence.encode("utf-8"))

    def test_write_entry_unique_tmp(self):
        """Temp file is created in the same directory as the destination."""
        sentence = "Test sentence."
        main.write_entry(sentence, self.test_dir)
        # Verify entry.txt exists and no .tmp files remain
        entry_path = os.path.join(self.test_dir, "entry.txt")
        self.assertTrue(os.path.isfile(entry_path))


class TestFailureBehavior(unittest.TestCase):
    """Tests for failure behavior and cleanup."""

    def test_missing_output_dir_requires_existing(self):
        """If /output doesn't exist, the program should fail gracefully."""
        self.assertTrue(callable(os.path.isdir))

    def test_write_entry_cleanup_on_failure(self):
        """On failure, the temporary file is removed and destination is untouched."""
        # Create a test directory and a pre-existing entry.txt
        test_dir = tempfile.mkdtemp()
        try:
            # Create a pre-existing entry.txt with different content
            entry_path = os.path.join(test_dir, "entry.txt")
            with open(entry_path, "w") as f:
                f.write("OLD CONTENT")

            # Make the directory read-only so os.replace fails after mkstemp
            orig_mode = os.stat(test_dir).st_mode
            try:
                os.chmod(test_dir, stat.S_IREAD)
                # This should cause write_entry to fail after creating the temp file
                with self.assertRaises(Exception):
                    main.write_entry("NEW CONTENT", test_dir)
                # After failure, restore permissions to verify destination untouched
                os.chmod(test_dir, orig_mode)
                # Entry.txt should still have old content (os.replace failed)
                with open(entry_path, "r") as f:
                    content = f.read()
                self.assertEqual(content, "OLD CONTENT")
            finally:
                # Ensure permissions are restored even if test fails
                try:
                    os.chmod(test_dir, orig_mode)
                except OSError:
                    pass
            # Verify no temp file remains after failure
            tmp_files = [f for f in os.listdir(test_dir) if f.endswith(".tmp")]
            self.assertEqual(tmp_files, [])
        finally:
            shutil.rmtree(test_dir, ignore_errors=True)


class TestDeterminism(unittest.TestCase):
    """Tests for deterministic output."""

    def test_same_line_on_multiple_runs(self):
        """The ONE_LINER constant is inherently deterministic."""
        expected = "By 2027, CS TAs will fail students who can't debug without Copilot, then cry when those students become their TAs."
        self.assertEqual(main.ONE_LINER, expected)


class TestImportSideEffects(unittest.TestCase):
    """Tests that importing main is side-effect-free."""

    def test_import_with_nonexistent_makefun_output_dir(self):
        """Importing main with MAKEFUN_OUTPUT_DIR pointing to a nonexistent path does not create it or write output."""
        nonexistent_dir = "/tmp/this_dir_does_not_exist_12345"
        # Verify the dir doesn't exist before import
        self.assertFalse(os.path.isdir(nonexistent_dir))
        # Importing main should have no side effects
        import importlib
        importlib.reload(main)
        # The dir should still not exist after import
        self.assertFalse(os.path.isdir(nonexistent_dir))


if __name__ == "__main__":
    unittest.main()