import sys
import argparse
from src.config import Config
from src.blog_generator import BlogGenerator


def parse_args():
    parser = argparse.ArgumentParser(description="AI Blog Agent - Version 5 (State-Driven Pipeline)")
    parser.add_argument(
        "query",
        nargs="?",
        type=str,
        help="The query or topic for the Markdown blog generation."
    )
    parser.add_argument(
        "--model",
        type=str,
        default=Config.MODEL_NAME,
        help=f"Ollama model name (default: {Config.MODEL_NAME})"
    )
    return parser.parse_args()


def main():
    args = parse_args()

    query = args.query
    if not query:
        print("=== AI Blog Agent (V5 State-Driven Pipeline) ===")
        query = input("Enter your blog query/topic: ").strip()

    if not query:
        print("Error: No query provided. Exiting.")
        sys.exit(1)

    print(f"\n[+] Initializing V5 State-Driven Pipeline (model: '{args.model}')...")
    print(f"[+] Query: '{query}'")

    try:
        generator = BlogGenerator()

        print("\n[Stage 1/4] Research Engine: Enriching BlogState with external research...")
        state, blog_content = generator.generate_blog(query)

        print("\n" + "=" * 60)
        print("STAGE 1 OUTPUT: BlogState.research_context SUMMARY")
        print("=" * 60)
        res_count = len(state.research_context.results) if state.research_context else 0
        print(f"Retrieved Research Results Count: {res_count}")
        if state.research_context:
            for idx, res in enumerate(state.research_context.results, 1):
                print(f"  {idx}. [{res.provider}] {res.title} ({res.url[:40]}...)")

        print("\n[Stage 2/4] BlogPlanner: Enriching BlogState with BlogBlueprint...")
        print("\n" + "=" * 60)
        print("STAGE 2 OUTPUT: BlogState.blueprint SUMMARY")
        print("=" * 60)
        blueprint = state.blueprint
        print(f"Title: {blueprint.title}")
        print(f"Target Audience: {blueprint.audience}")
        print(f"Estimated Reading Time: {blueprint.estimated_read_time}")
        print(f"Planned Sections Count: {len(blueprint.sections)}")
        for idx, sec in enumerate(blueprint.sections, 1):
            print(f"  {idx}. [{sec.id}] {sec.heading} (Status: {sec.status.value})")

        print("\n[Stage 3/4] BlogWriter: Generating section content section-by-section...")
        print("\n" + "=" * 60)
        print("STAGE 3 OUTPUT: SECTION GENERATION STATUS")
        print("=" * 60)
        for idx, sec in enumerate(blueprint.sections, 1):
            char_count = len(sec.generated_content)
            print(f"  {idx}. [{sec.id}] {sec.heading} -> Status: {sec.status.value} ({char_count} chars)")

        print("\n[Stage 4/4] MarkdownAssembler: Assembling BlogState into final Markdown...")
        saved_file = generator.save_blog(query, blog_content)

        print("\n" + "=" * 60)
        print("FINAL ASSEMBLED MARKDOWN BLOG")
        print("=" * 60)
        print(blog_content)
        print("=" * 60)
        print(f"\n[SUCCESS] V5 Pipeline complete! Blog saved to: {saved_file}")

    except Exception as err:
        print(f"\n[ERROR] V5 Pipeline execution failed: {err}")
        sys.exit(1)


if __name__ == "__main__":
    main()
