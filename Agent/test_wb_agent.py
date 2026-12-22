#!/usr/bin/env python3
"""
Tests for wb_agent.py.

The external LLM is ALWAYS mocked: every invocation of the LLM goes through
mock_llm.py, either by pointing wb_agent.LLM_BIN at it in-process, or by
setting LLM_BIN in the environment for subprocess (CLI) tests.

Run:
  python3 -m unittest test_wb_agent -v        (from the Agent directory)
  python3 -m pytest test_wb_agent.py -v       (if pytest is installed)
"""
import json, os, subprocess, sys, tempfile, unittest
from argparse import Namespace
from pathlib import Path

__AGENT_DIR : Path = Path(__file__).resolve().parent
sys.path.insert(0, str(__AGENT_DIR))

import wb_agent
import mock_llm

MOCK_LLM_PATH : Path = __AGENT_DIR / "mock_llm.py"
WB_AGENT_PATH : Path = __AGENT_DIR / "wb_agent.py"
SEP = wb_agent.CONST.ASCII_SEP

# Module globals that tests monkeypatch; restored in tearDown.
PATCHED_GLOBALS = [
    "LLM_BIN", "WB__TAXONOMY", "WB__MIN_CHARS", "WB__MAX_TAGS",
    "WB__BATCH_CHARS", "WB__SUGGESTIONS"
]

LONG_PARA = ( """\
This is a sufficiently long paragraph about project management,
risk analysis and software delivery that passes the minimum length
threshold for tagging candidates.

This is a second long paragraph about another finances,
stocks, investment and also with a minimum length threshold
for tagging candidates.
"""
)

def getTmpPath(case: str) -> Path:
  return Path(
   tempfile.mkdtemp(prefix=f"test_{case}",  dir=wb_agent.tmpDir() )
  )

class BaseTestCase(unittest.TestCase):
  def setUp(self):
    wb_agent.LLM_BIN = str(MOCK_LLM_PATH)
    self.tmp = getTmpPath(type(self).__name__)
    wb_agent.WB__SUGGESTIONS = str(self.tmp / "tag_suggestions.txt")
    self._cwd = os.getcwd()

  def tearDown(self):
    os.chdir(self._cwd)

  def write_taxnorm(self, text: str = mock_llm.MOCK_TAXONOMY_RESPONSE) -> Path:
    p = self.tmp / "tax.norm"
    p.write_text(text)
    return p

# ──── split_markdown ────────────────────────────────────────────────

class TestSplitMarkdown(BaseTestCase):
  def test_empty(self):
    self.assertEqual(wb_agent.split_markdown(""), "")

  def test_single_para(self):
    self.assertEqual(
      wb_agent.split_markdown("Hello world\n"),
      f"1 para\nHello world\n{SEP}",
    )

  def test_heading(self):
    self.assertEqual(
      wb_agent.split_markdown("# Title\n"),
      f"1 heading\n# Title\n{SEP}",
    )

  def test_code_fence(self):
    self.assertEqual(
      wb_agent.split_markdown("```py\nx = 1\n```\n"),
      f"1 code\n```py\nx = 1\n```\n{SEP}",
    )

  def test_tagline(self):
    self.assertEqual(
      wb_agent.split_markdown("[[a.b]]\n"),
      f"1 tagline\n[[a.b]]\n{SEP}",
    )

  def test_tagged_block(self):
    self.assertEqual(
      wb_agent.split_markdown("[[a.b]]\nsome text\n"),
      f"1 tagged\n[[a.b]]\nsome text\n{SEP}",
    )

  def test_blank_lines_become_lead_of_next_block(self):
    self.assertEqual(
      wb_agent.split_markdown("Para one\n\nPara two\n"),
      f"1 para\nPara one\n{SEP}2 para\n\nPara two\n{SEP}",
    )

  def test_trailing_blank_lines_become_tail(self):
    self.assertEqual(
      wb_agent.split_markdown("Para\n\n\n"),
      f"1 para\nPara\n{SEP}2 tail\n\n\n{SEP}",
    )

  def test_mixed_document(self):
    md = "# H\n\npara one\n\n```\ncode\n```\n\n[[t.s]]\n"
    out = wb_agent.split_markdown(md)
    headers = [b.split("\n", 1)[0] for b in out.split(SEP) if b]
    self.assertEqual(headers, ["1 heading", "2 para", "3 code", "4 tagline"])

# ──── norm_taxonomy_file ────────────────────────────────────────────

class TestNormTaxonomyFile(BaseTestCase):
  def test_filters_dedupes_sorts(self):
    text = "b.y\na.x\na.x\nbad line\nx\n1.2\n"
    self.assertEqual(
      wb_agent.norm_taxonomy_file(text),
      ["1.2", "a.x", "b.y"],
    )

  def test_empty(self):
    self.assertEqual(wb_agent.norm_taxonomy_file(""), [])


# ──── parse_tag_response ────────────────────────────────────────────

class TestParseTagResponse(BaseTestCase):
  def test_valid_json_with_suggestions(self):
    taxnorm = self.write_taxnorm()
    resp = json.dumps({
      "1": [mock_llm.TAX_ALLOWED[0],mock_llm.TAX_ALLOWED[1]],
      "suggestions": ["new.tag1"],
    })
    tagmap, invalid = wb_agent.parse_tag_response(resp, taxnorm)
    self.assertEqual(tagmap, {"1": f"{mock_llm.TAX_ALLOWED[0]},{mock_llm.TAX_ALLOWED[1]}"})
    self.assertTrue(invalid)
    sugg = Path(wb_agent.WB__SUGGESTIONS).read_text()
    self.assertIn("PROPOSED: new.tag1", sugg)

  def test_unknown_tag_rejected(self):
    taxnorm = self.write_taxnorm()
    resp = json.dumps({"2": ["bad.tag", mock_llm.TAX_ALLOWED[0]]})
    tagmap, invalid = wb_agent.parse_tag_response(resp, taxnorm)
    self.assertEqual(tagmap, {"2": mock_llm.TAX_ALLOWED[0]})
    self.assertTrue(invalid)
    sugg = Path(wb_agent.WB__SUGGESTIONS).read_text()
    self.assertIn("REJECTED (not in taxonomy): bad.tag", sugg)

  def test_invalid_json_returns_empty(self):
    taxnorm = self.write_taxnorm()
    tagmap, invalid = wb_agent.parse_tag_response("not json at all", taxnorm)
    self.assertEqual(tagmap, {})
    self.assertTrue(invalid)

  def test_non_list_value_gives_empty_tags(self):
    taxnorm = self.write_taxnorm()
    resp = json.dumps({"3": "topic1.sub1"})
    tagmap, invalid = wb_agent.parse_tag_response(resp, taxnorm)
    self.assertEqual(tagmap, {"3": ""})
    self.assertFalse(invalid)

  def test_max_tags_truncation(self):
    taxnorm = self.write_taxnorm()
    wb_agent.WB__MAX_TAGS = 2
    resp = json.dumps({"4": [mock_llm.T1_1, mock_llm.T1_2, mock_llm.T2_1 ]})
    tagmap, invalid = wb_agent.parse_tag_response(resp, taxnorm)
    wb_agent.WB__MAX_TAGS = 5
    self.assertEqual(tagmap, {"4": f"{mock_llm.T1_1},{mock_llm.T1_2}"})
    self.assertFalse(invalid)

  def test_non_numeric_keys_ignored_and_blank_tags_filtered(self):
    taxnorm = self.write_taxnorm()
    resp = json.dumps({"abc": ["topic1.sub1"], "5": ["", "   ", mock_llm.T1_1, mock_llm.T1_2 ]})
    tagmap, invalid = wb_agent.parse_tag_response(resp, taxnorm)
    self.assertFalse(invalid)
    self.assertEqual(tagmap, {"5": f"{mock_llm.T1_1},{mock_llm.T1_2}"})

# ──── split_blocks ──────────────────────────────────────────────────

class TestSplitBlocks(BaseTestCase):
  def test_parse_blocks(self):
    md = self.tmp / "sample.md"
    md.write_text("# H\n\nLong text here\n")
    blocks = wb_agent.split_blocks(md)
    self.assertEqual(
      blocks,
      [("1 heading", "# H\n"), ("2 para", "\nLong text here\n")],
    )


# ──── run_llm_call via mock LLM ─────────────────────────────────────

class TestRunLlmCallWithMock(BaseTestCase):
  def test_tagger_prompt_returns_mock_tagged_response(self):
    resp = wb_agent.run_llm_call(
      sys_prompt=wb_agent.PROMPT_TAGGER,
      instructions="tag them",
      payload="payload",
    )
    self.assertEqual(resp.strip(), mock_llm.MOCK_TAGGER_RESPONSE)

  def test_taxonomy_prompt_returns_mock_taxonomy_response(self):
    resp = wb_agent.run_llm_call(
      sys_prompt="You are a taxonomy designer for notes.",
      instructions="design it",
      payload="payload",
    )
    self.assertEqual(resp.strip(), mock_llm.MOCK_TAXONOMY_RESPONSE)


# ──── funTagFile via mock ───────────────────────────────────────────
class TestFunTagFileWithMock(BaseTestCase):
  def _make_files(self):
    global LONG_PARA
    tax : Path = self.tmp / wb_agent.WB__TAXONOMY
    tax.write_text("topic1.sub1\n")
    wb_agent.WB__TAXONOMY = str(tax)
    wb_agent.WB__MIN_CHARS = 10
    md = self.tmp / "sample.md"
    md.write_text(f"# Notes\n\n{LONG_PARA}")
    return md

  def _spy_llm(self):
    calls = []
    original = wb_agent.run_llm_call

    def spy(sys_prompt, instructions, payload, verbose=False):
      calls.append({"sys_prompt": sys_prompt, "payload": payload})
      return original(sys_prompt=sys_prompt, instructions=instructions,
              payload=payload, verbose=verbose)

    wb_agent.run_llm_call = spy
    self.addCleanup(setattr, wb_agent, "run_llm_call", original)
    return calls

  def test_pipeline_runs_through_mock_and_backs_up(self):
    global LONG_PARA
    md = self._make_files()
    original_content = md.read_text()
    calls = self._spy_llm()

    tagged = wb_agent.funTagFile(str(md))

    # mock returns non-JSON, so no tags are inserted, but the LLM was called
    self.assertEqual(tagged, 0)
    self.assertEqual(len(calls), 1)
    # TODO:(qa) Externalize "You are ..." string.
    self.assertIn(wb_agent.PROMPT_TAGGER, calls[0]["sys_prompt"])
    self.assertIn(LONG_PARA[:20], calls[0]["payload"])
    # backup created, original content preserved (no parseable tags)
    self.assertTrue(md.with_suffix(".backup").exists())
    self.assertEqual(md.read_text(), original_content)

  def test_nothing_to_tag_short_circuits_without_llm_call(self):
    tax : Path = self.tmp / wb_agent.WB__TAXONOMY
    tax.write_text("topic1.sub1\n")
    wb_agent.WB__TAXONOMY = str(tax)
    wb_agent.WB__MIN_CHARS = 10
    md = self.tmp / "only_heading.md"
    md.write_text("# Just a heading\n")
    calls = self._spy_llm()

    tagged = wb_agent.funTagFile(str(md))

    self.assertEqual(tagged, 0)
    self.assertEqual(calls, [])


# ──── cmd_build_txy via mock LLM ────────────────────────────────────
class TestCmdBuildTaxonomyWithMock(BaseTestCase):
  def test_build_taxonomy_writes_mock_tag(self):
    os.chdir(self.tmp)
    (self.tmp / "notes.md").write_text("# Notes\n\nSome content here.\n")
    # wb_agent.WB__TAXONOMY = str(self.tmp / wb_agent.WB__TAXONOMY)
    args = Namespace(recursive=False, verbose=False)

    wb_agent.cmd_build_txy(args)

    out = (self.tmp / wb_agent.WB__TAXONOMY).read_text()
    self.assertEqual(out.strip(), mock_llm.MOCK_TAXONOMY_RESPONSE)

# ──── require_taxonomy ──────────────────────────────────────────────

class TestRequireTaxonomy(BaseTestCase):

  def test_existing_taxonomy_returned(self):
    tax : Path = self.tmp / wb_agent.WB__TAXONOMY
    tax.write_text("a.b\n")
    wb_agent.WB__TAXONOMY = str(tax)
    self.assertEqual(wb_agent.require_taxonomy(), ["a.b"])

# ──── CLI (subprocess) tests ────────────────────────────────────────

class TestCliWithMockLlm(unittest.TestCase):
  """End-to-end CLI tests; LLM_BIN env var points at mock_llm.py."""

  def setUp(self):
    self.tmp = getTmpPath(type(self).__name__)
    self.env = dict(os.environ, LLM_BIN=str(MOCK_LLM_PATH))

  def run_cli(self, *cli_args):
    return subprocess.run(
      [sys.executable, str(WB_AGENT_PATH), *cli_args],
      cwd=self.tmp, env=self.env,
      capture_output=True, text=True, timeout=60, )

  def test_no_args_exits_nonzero(self):
    result = self.run_cli()
    self.assertEqual(result.returncode, 1)
    self.assertIn("wb_agent.py", result.stdout)

  def test_build_taxonomy_cli(self):
    (self.tmp / "sample.md").write_text("# N\n\nSome notes content.\n")
    result = self.run_cli("build-taxonomy")
    self.assertEqual(result.returncode, 0, msg=result.stderr)
    tax : Path = self.tmp / wb_agent.WB__TAXONOMY
    self.assertTrue(tax.exists())
    self.assertEqual(tax.read_text().strip(), mock_llm.MOCK_TAXONOMY_RESPONSE)

if __name__ == "__main__":
    unittest.main()
