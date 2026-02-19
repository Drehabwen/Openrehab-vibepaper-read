
from pathlib import Path


class Config:
    BASE_DIR = Path(__file__).parent.parent.parent
    SOURCE_DIR = BASE_DIR
    ZONGSHU_DIR = SOURCE_DIR / "综述类"
    SHIYAN_DIR = SOURCE_DIR / "实验类"
    
    WORKFLOW_DIR = BASE_DIR / "workflow"
    OUTPUT_DIR = WORKFLOW_DIR / "output"
    IMAGES_DIR = OUTPUT_DIR / "images"
    LOGS_DIR = WORKFLOW_DIR / "logs"
    
    OUTPUT_ZONGSHU = OUTPUT_DIR / "综述类"
    OUTPUT_SHIYAN = OUTPUT_DIR / "实验类"
    
    @classmethod
    def init_dirs(cls):
        dirs = [
            cls.OUTPUT_DIR,
            cls.IMAGES_DIR,
            cls.LOGS_DIR,
            cls.OUTPUT_ZONGSHU,
            cls.OUTPUT_SHIYAN
        ]
        for d in dirs:
            d.mkdir(parents=True, exist_ok=True)

