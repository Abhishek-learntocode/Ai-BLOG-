import sys
import argparse
from src.config import Config
from src.blog_generator import BlogGenerator


def parse_args():
    parser = argparse.ArgumentParser(description="AI Blog Agent - Version 3 (LangChain)")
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
        print("=== AI Blog Agent (V3 LangChain Pipeline) ===")
        query = input("Enter your blog query/topic: ").strip()

    if not query:
        print("Error: No query provided. Exiting.")
        sys.exit(1)

    print(f"\n[+] Initializing V3 LangChain Pipeline (model: '{args.model}')...")
    print(f"[+] Query: '{query}'")

    try:
        generator = BlogGenerator()

        print("\n[Stage 1/2] BlogPlanner: Generating BlogBlueprint via ChatOllama with structured output...")
        blueprint, blog_content = generator.generate_blog(query)

        print("\n" + "=" * 60)
        print("STAGE 1 OUTPUT: GENERATED BLOG BLUEPRINT")
        print("=" * 60)
        print(f"Title: {blueprint.title}")
        print(f"Target Audience: {blueprint.audience}")
        print(f"Estimated Reading Time: {blueprint.estimated_read_time}")
        print(f"Planned Sections Count: {len(blueprint.sections)}")
        for idx, sec in enumerate(blueprint.sections, 1):
            print(f"  {idx}. {sec.heading}")

        print("\n[Stage 2/2] BlogWriter: Expanding Blueprint into Markdown Blog...")
        saved_file = generator.save_blog(query, blog_content)

        print("\n" + "=" * 60)
        print("STAGE 2 OUTPUT: FINAL GENERATED MARKDOWN BLOG")
        print("=" * 60)
        print(blog_content)
        print("=" * 60)
        print(f"\n[SUCCESS] Pipeline complete! Blog saved to: {saved_file}")

    except Exception as err:
        print(f"\n[ERROR] Pipeline execution failed: {err}")
        sys.exit(1)


if __name__ == "__main__":
    main()
