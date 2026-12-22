#!/usr/bin/env python3
"""
mock_llm.py — mock executable for the `llm` CLI, used for testing wb_agent.py.

Usage:
  export LLM_BIN=/path/to/mock_llm.py
  $ python3 wb_agent.py build-taxonomy
  $ python3 wb_agent.py tag <file.md>

Behavior (matches on any CLI argument or stdin):
  - contains "You are an automatic paragraph tagger" -> prints "mock llm tagged response"
  - contains "You are a taxonomy designer"           -> prints "mock_topic1.mock_subtopic1"
  - otherwise                                        -> prints "mock llm generic response"
"""
import sys, json

T1_1="mock_topic1.mock_subtopic1"
T1_2="mock_topic1.mock_subtopic2"
T2_1="mock_topic2.mock_subtopic1"
T2_2="mock_topic2.mock_subtopic2"
T3_1="mock_topic3.mock_subtopic1"
T3_2="mock_topic3.mock_subtopic2"


MOCK_TAGGER_RESPONSE_OBJ = {
  "1": [ T1_1, T1_2],
  "2": [ T2_1, T2_2] , 
  "suggestions": ["new.tag1"]
}
MOCK_TAGGER_RESPONSE = json.dumps(MOCK_TAGGER_RESPONSE_OBJ)

TAX_ALLOWED=[ T1_1 ,T1_2 ,T2_1 ,T2_2 ]

MOCK_TAXONOMY_RESPONSE = f"""\
{TAX_ALLOWED[0]}
{TAX_ALLOWED[1]}
{TAX_ALLOWED[2]}
{TAX_ALLOWED[3]}
""".strip()

def main() -> None:
  args_text = " ".join(sys.argv[1:])
  stdin_text = sys.stdin.read() if not sys.stdin.isatty() else ""
  haystack = args_text + "\n" + stdin_text

  # TODO:(qa) Externalize constants to detect prompt in wb_agent.py
  if "You are an automatic paragraph tagger" in haystack:
    print(MOCK_TAGGER_RESPONSE)
  elif "You are a taxonomy designer" in haystack:
    print(MOCK_TAXONOMY_RESPONSE)
  else:
    raise Exception("input Prompt not contemplated")


if __name__ == "__main__":
  main()
