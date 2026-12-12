import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.marketplace_resume import SellerDocument, client_from_environment, parse_and_index


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("usage: python examples/run_parse.py SELLER_ID PDF_INPUT")
    result = parse_and_index(SellerDocument(sys.argv[1], sys.argv[2]), client_from_environment())
    print(json.dumps({"seller_id": result.seller_id, "fields": result.fields, "indexed": result.indexed}, indent=2))


if __name__ == "__main__":
    main()
