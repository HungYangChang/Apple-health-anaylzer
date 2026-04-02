import os, sys, time
from src.parser.xml_parser import parse_export

DEFAULT_EXPORT_PATH = os.path.join("exports", "export.xml")
DEFAULT_OUTPUT_DIR = "data"

def main():
    export_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_EXPORT_PATH
    if not os.path.exists(export_path):
        print(f"Error: Export file not found at '{export_path}'")
        print("Please place your Apple Health export.xml in the exports/ folder.")
        print("  On iPhone: Health app > Profile > Export All Health Data")
        sys.exit(1)
    print(f"Parsing {export_path}...")
    start = time.time()
    counts = parse_export(export_path, DEFAULT_OUTPUT_DIR)
    elapsed = time.time() - start
    print(f"\nDone in {elapsed:.1f}s. Parsed {sum(counts.values())} records across {len(counts)} metric types:")
    for metric, count in sorted(counts.items()):
        print(f"  {metric}: {count:,} records")
    print(f"\nData saved to {DEFAULT_OUTPUT_DIR}/")

if __name__ == "__main__":
    main()
