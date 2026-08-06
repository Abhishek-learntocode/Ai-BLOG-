import sys
import argparse
from src.config import Config
from src.blog_generator import BlogGenerator


def parse_args():
    parser = argparse.ArgumentParser(description="AI Blog Agent - V1 Scope")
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
        print("=== AI Blog Agent (V1 Scope) ===")
        query = input("Enter your blog query/topic: ").strip()
    
    if not query:
        print("Error: No query provided. Exiting.")
        sys.exit(1)

    print(f"\n[+] Initializing generation for model: '{args.model}'...")
    print(f"[+] Query: '{query}'")
    print("[+] Requesting Markdown blog output from local LLM...\n")

    try:
        generator = BlogGenerator()
        blog_content = generator.generate_blog(query)
        saved_file = generator.save_blog(query, blog_content)

        print("=" * 60)
        print("GENERATED MARKDOWN BLOG:")
        print("=" * 60)
        print(blog_content)
        print("=" * 60)
        print(f"\n[SUCCESS] Blog saved to: {saved_file}")

    except Exception as err:
        print(f"\n[ERROR] Blog generation failed: {err}")
        sys.exit(1)


if __name__ == "__main__":
    main()
