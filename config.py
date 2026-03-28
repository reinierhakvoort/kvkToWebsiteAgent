from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Firecrawl
    FIRECRAWL_API_KEY: str = ""

    # Vercel
    VERCEL_TOKEN: str = ""
    VERCEL_TEAM_ID: str = ""

    # Anthropic
    ANTHROPIC_API_KEY: str = ""

    # AI generation
    GENERATION_MODEL: str = "claude-haiku-4-5-20251001"
    GENERATION_MAX_TOKENS: int = 16384

    # Scoring thresholds
    LIGHTHOUSE_COMBINED_MAX: float = 50.0
    LIGHTHOUSE_SINGLE_CATEGORY_MAX: float = 40.0

    # Employee filters
    MIN_EMPLOYEES: int = 5
    MAX_EMPLOYEES: int = 20

    # Paths
    BASE_DIR: Path = Path(__file__).parent
    DATA_DIR: Path = Path(__file__).parent / "data"
    OUTPUT_DIR: Path = Path(__file__).parent / "output"
    PROMPTS_DIR: Path = Path(__file__).parent / "prompts"
    SCAFFOLD_DIR: Path = Path(__file__).parent / "scaffold"
    DB_PATH: Path = Path(__file__).parent / "data" / "bot.db"
    OUTREACH_CSV_PATH: Path = Path(__file__).parent / "data" / "outreach.csv"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()

THRESHOLDS = {
    "lighthouse_combined_max": settings.LIGHTHOUSE_COMBINED_MAX,
    "lighthouse_single_category_max": settings.LIGHTHOUSE_SINGLE_CATEGORY_MAX,
    "visual_score_max": 60,
    "mobile_responsive": False,
}
