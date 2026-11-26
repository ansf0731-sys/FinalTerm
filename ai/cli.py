"""F2 headless verification CLI (terminal evidence helper).

QODER-ADD file: ai/cli.py
Usage:
    .venv\\Scripts\\python.exe cli.py "오늘 저녁 5799 person 사진"
    .venv\\Scripts\\python.exe cli.py "오늘 저녁 5799 person 사진" --no-llm
"""
import argparse
import json
import sys

# QODER-ADD: Windows console defaults to GBK; force UTF-8 for Korean/Chinese output
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import bot
import retrieval


def main():
    parser = argparse.ArgumentParser(description="F2 retrieval/answer CLI")
    parser.add_argument("question", nargs="+", help="natural-language question")
    parser.add_argument("--no-llm", action="store_true", help="skip Ollama, print retrieval only")
    args = parser.parse_args()
    question = " ".join(args.question)

    filters = retrieval.parse_question(question)
    print("[1] question:", question)
    print("[2] filters:", json.dumps(filters, ensure_ascii=False, default=str))

    if args.no_llm:
        hits = retrieval.search_posts(question)
        print("[3] hits:", len(hits))
        print(json.dumps(hits, ensure_ascii=False, indent=2))
        return

    try:
        answer, hits = bot.ask(question)
        print("[3] hits:", len(hits))
        print(json.dumps(hits, ensure_ascii=False, indent=2))
        print("[4] answer:\n" + answer)
    except Exception as exc:
        print("[3] LLM error:", exc)
        answer, hits = bot.retrieval_only_answer(question)
        print("[4] fallback answer:\n" + answer)


if __name__ == "__main__":
    main()