"""
Configuration file for the Automated Report Generation System
"""

# OpenAI Configuration
OPENAI_MODEL = "gpt-3.5-turbo"
OPENAI_MAX_TOKENS = 1000
OPENAI_TEMPERATURE = 0.7

# Web Scraping Configuration
MAX_WEB_PAGES = 5
REQUEST_DELAY = 1.0  # seconds
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"

# Chart Configuration
DEFAULT_THEME = "plotly_white"
MAX_CHARTS_PER_TABLE = 5
CHART_WIDTH = 800
CHART_HEIGHT = 600

# PDF Configuration
PDF_PAGE_SIZE = "A4"
PDF_MARGIN = 72  # points
PDF_FONT_SIZE = 11

# File Processing Configuration
MAX_FILE_SIZE_MB = 50
SUPPORTED_FORMATS = ['.pdf', '.docx', '.xlsx', '.xls']
TEMP_DIR = "data"
OUTPUT_DIR = "output"

# Report Configuration
DEFAULT_TONE = "Formal"
DEFAULT_LANGUAGE = "English"
MAX_CONTENT_LENGTH = 12000  # characters

# Logging Configuration
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

