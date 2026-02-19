
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from modules import BatchProcessor


def main():
    print("="*60)
    print("PDF to Markdown Workflow")
    print("="*60)
    
    processor = BatchProcessor()
    processor.run()


if __name__ == "__main__":
    main()

