from arxiv_daily import ArxivDaily
import argparse
import os
from dotenv import load_dotenv

load_dotenv()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Arxiv Daily - SiliconFlow Local Edition")
    parser.add_argument("--categories", nargs="+", help="arXiv categories", required=True)
    parser.add_argument("--max_paper_num", type=int, help="Number of top papers to keep", default=60)
    parser.add_argument(
        "--max_entries", type=int, help="Number of papers to fetch per category", default=100
    )
    parser.add_argument(
        "--model",
        type=str,
        help="SiliconFlow model name (defaults to SILICONFLOW_MODEL env var)",
        default=os.getenv("SILICONFLOW_MODEL", "deepseek-ai/DeepSeek-V3"),
    )
    parser.add_argument(
        "--save", action="store_true", help="Save the report to a local file."
    )
    parser.add_argument("--save_dir", type=str, default="./arxiv_history")

    parser.add_argument(
        "--description",
        type=str,
        help="Path to the file that describes your interested research area.",
        default="description.txt",
    )

    parser.add_argument("--temperature", type=float, help="Temperature", default=0.7)
    parser.add_argument("--num_workers", type=int, help="Number of workers", default=4)
    parser.add_argument(
        "--title", type=str, help="Title of the report", default="Daily arXiv"
    )

    args = parser.parse_args()

    base_url = os.getenv("SILICONFLOW_BASE_URL", "https://api.siliconflow.cn/v1")
    api_key = os.getenv("SILICONFLOW_API_KEY")
    assert api_key is not None, (
        "SILICONFLOW_API_KEY is required. Set it in .env or environment variable."
    )

    with open(args.description, "r") as f:
        args.description = f.read()

    # Test LLM availability
    from llm.GPT import GPT

    try:
        model = GPT(args.model, base_url, api_key)
        model.inference("Hello, who are you?")
    except Exception as e:
        print(e)
        assert False, "Model not initialized successfully."

    if args.save:
        os.makedirs(args.save_dir, exist_ok=True)
    else:
        args.save_dir = None

    arxiv_daily = ArxivDaily(
        args.categories,
        args.max_entries,
        args.max_paper_num,
        args.model,
        base_url,
        api_key,
        args.description,
        args.num_workers,
        args.temperature,
        args.save_dir,
    )

    recommendations = arxiv_daily.get_recommendation()
    arxiv_daily.render_email(recommendations)

    print("Done. Report saved locally.")
    if args.save_dir:
        print(f"Output directory: {os.path.abspath(args.save_dir)}")
