"""
Configuration management for Faculty-Company Matching Engine
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Base configuration"""
    
    # Project paths
    BASE_DIR = Path(__file__).parent
    DATA_DIR = BASE_DIR / "data"
    CACHE_DIR = BASE_DIR / "cache"
    OUTPUT_DIR = BASE_DIR / "output"
    
    # GitHub Copilot (using VS Code's built-in authentication)
    # No API key needed - uses your VS Code GitHub Copilot login
    COPILOT_MODEL = "claude-3.5-sonnet"  # Same model as Bedrock, no extra cost
    MAX_TOKENS = 2000
    TEMPERATURE = 0.3
    
    # Microsoft Fabric
    FABRIC_SERVER = os.getenv('FABRIC_SERVER')
    FABRIC_DATABASE = os.getenv('FABRIC_DATABASE')
    FABRIC_LAKEHOUSE_PATH = os.getenv('FABRIC_LAKEHOUSE_PATH')  # e.g., C:\Users\...\OneLake\MyWorkspace\MyLakehouse.Lakehouse\Files
    FACULTY_TABLE = os.getenv('FACULTY_TABLE', 'lh_silver.40core_faculty_catalog')
    COMPANY_LIST_TABLE = os.getenv('COMPANY_LIST_TABLE', 'dbo.company_list')
    COMPANY_PROFILES_TABLE = os.getenv('COMPANY_PROFILES_TABLE', 'lh_silver.company_profiles')
    MATCH_RESULTS_TABLE = os.getenv('MATCH_RESULTS_TABLE', 'lh_silver.40_core_faculty_company_alignment')
    
    # Processing settings
    RATE_LIMIT_DELAY = int(os.getenv('RATE_LIMIT_DELAY', 2))
    BATCH_SIZE = int(os.getenv('BATCH_SIZE', 10))
    MAX_RETRIES = int(os.getenv('MAX_RETRIES', 3))
    
    # Scoring thresholds
    HOT_LEAD_THRESHOLD = 85
    PRIORITY_THRESHOLD = 70
    MEDIUM_THRESHOLD = 50
    
    # Cache settings
    CACHE_EXPIRY_DAYS = 90
    
    # Environment
    ENV = os.getenv('ENV', 'development')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    
    @classmethod
    def validate(cls):
        """Validate required configuration"""
        errors = []
        
        # GitHub Copilot authentication is handled by VS Code - no key needed
        # Just verify Fabric connection settings
        
        if not cls.FABRIC_SERVER:
            errors.append("FABRIC_SERVER is required for Fabric connection")
        
        if not cls.FABRIC_DATABASE:
            errors.append("FABRIC_DATABASE is required for Fabric connection")
        
        if errors:
            raise ValueError(f"Configuration errors:\n" + "\n".join(f"  - {e}" for e in errors))
        
        # Create directories if they don't exist
        for directory in [cls.DATA_DIR, cls.CACHE_DIR, cls.OUTPUT_DIR]:
            directory.mkdir(exist_ok=True)
        
        return True
    
    @classmethod
    def print_config(cls):
        """Print current configuration (hiding sensitive data)"""
        print("="*60)
        print("CONFIGURATION")
        print("="*60)
        print(f"Environment: {cls.ENV}")
        print(f"Debug Mode: {cls.DEBUG}")
        print(f"AI Provider: GitHub Copilot (via VS Code)")
        print(f"Model: {cls.COPILOT_MODEL}")
        print(f"Fabric Server: {cls.FABRIC_SERVER or '❌ Missing'}")
        print(f"Fabric Database: {cls.FABRIC_DATABASE or '❌ Missing'}")
        print(f"Rate Limit: {cls.RATE_LIMIT_DELAY}s between requests")
        print(f"Batch Size: {cls.BATCH_SIZE}")
        print(f"Cache Expiry: {cls.CACHE_EXPIRY_DAYS} days")
        print("="*60)


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    # Use smaller batches for testing
    BATCH_SIZE = 5


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    RATE_LIMIT_DELAY = 3  # Be more conservative
    BATCH_SIZE = 20  # Process more at once


# Select config based on environment
config_map = {
    'development': DevelopmentConfig,
    'production': ProductionConfig
}

config = config_map.get(os.getenv('ENV', 'development'), DevelopmentConfig)
