import sys
import argparse
from src.config import Config
from src.blog_generator import BlogGenerator


def parse_args():
    parser = argparse.ArgumentParser(description="AI Blog Agent - Version 4 (Online Research)")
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
        print("=== AI Blog Agent (V4 Online Research Pipeline) ===")
        query = input("Enter your blog query/topic: ").strip()

    if not query:
        print("Error: No query provided. Exiting.")
        sys.exit(1)

    print(f"\n[+] Initializing V4 Pipeline (model: '{args.model}')...")
    print(f"[+] Query: '{query}'")

    try:
        generator = BlogGenerator()

        print("\n[Stage 1/3] Research Engine: Gathering knowledge from DuckDuckGo, Wikipedia, & Arxiv...")
        research_context, blueprint, blog_content = generator.generate_blog(query)

        print("\n" + "=" * 60)
        print("STAGE 1 OUTPUT: RESEARCH CONTEXT SUMMARY")
        print("=" * 60)
        print(f"Retrieved Research Results Count: {len(research_context.results)}")
        for idx, res in enumerate(research_context.results, 1):
            print(f"  {idx}. [{res.provider}] {res.title} ({res.url[:45]}...)")

        print("\n[Stage 2/3] BlogPlanner: Constructing BlogBlueprint using Research Context...")
        print("\n" + "=" * 60)
        print("STAGE 2 OUTPUT: GENERATED BLOG BLUEPRINT")
        print("=" * 60)
        print(f"Title: {blueprint.title}")
        print(f"Target Audience: {blueprint.audience}")
        print(f"Estimated Reading Time: {blueprint.estimated_read_time}")
        print(f"Planned Sections Count: {len(blueprint.sections)}")
        for idx, sec in enumerate(blueprint.sections, 1):
            print(f"  {idx}. {sec.heading}")

        print("\n[Stage 3/3] BlogWriter: Synthesizing Research & Blueprint into Markdown...")
        saved_file = generator.save_blog(query, blog_content)

        print("\n" + "=" * 60)
        print("STAGE 3 OUTPUT: FINAL GENERATED MARKDOWN BLOG")
        print("=" * 60)
        print(blog_content)
        print("=" * 60)
        print(f"\n[SUCCESS] V4 Pipeline complete! Blog saved to: {saved_file}")

    except Exception as err:
        print(f"\n[ERROR] V4 Pipeline execution failed: {err}")
        sys.exit(1)


if __name__ == "__main__":
    main()
