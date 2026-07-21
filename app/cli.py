"""
EvidenceOps Agent - Command-Line Interface

Interactive CLI for the governed research agent.
Supports draft-review-approve workflow with human-in-the-loop.
"""

from __future__ import annotations

import asyncio
import logging

from app.orchestrator import run_research

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

# Disable noisy loggers from libraries
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logging.getLogger("llama_index").setLevel(logging.WARNING)


async def main() -> None:
    """Run the EvidenceOps Agent CLI."""
    print("=" * 60)
    print("  EvidenceOps Agent — Governed Research Assistant")
    print("  Type 'exit' or 'quit' to stop.")
    print("=" * 60)

    while True:
        try:
            question = input("\nResearch question: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break

        if question.lower() in {"exit", "quit"}:
            print("Goodbye.")
            break

        if not question:
            continue

        if len(question) < 10:
            print(
                "Please enter a more specific research "
                "question (at least 10 characters)."
            )
            continue

        # ── Step 1: Produce a draft (no save permission) ──
        print("\n→ Producing research draft...\n")
        draft = await run_research(question, approved_to_save=False)
        print("\n--- Draft ---\n")
        print(draft)

        # ── Step 2: Ask for approval ──
        approval = (
            input("\nSave an approved final report? [y/N]: ")
            .strip()
            .lower()
        )

        if approval == "y":
            print("\n→ Running with approval...\n")
            final_result = await run_research(
                question, approved_to_save=True
            )
            print("\n--- Final Run ---\n")
            print(final_result)
        else:
            print("\nReport not saved. You can refine your question and try again.")


if __name__ == "__main__":
    asyncio.run(main())
