"""
Configuration and environment settings
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration"""
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-key-change-in-production')
    DEBUG = False
    TESTING = False
    
    # OpenAI
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4-turbo')
    
    # Database
    DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://localhost/medical_reports')
    
    # Vector Store
    CHROMA_DB_PATH = os.getenv('CHROMA_DB_PATH', './chroma_db')
    EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL', 'text-embedding-3-small')
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    # Application
    MAX_REPORT_SIZE = 50000  # Max characters in a report
    MAX_SOURCES_TO_RETRIEVE = 10
    CONFIDENCE_THRESHOLD = 0.6  # Minimum confidence for safe recommendations
    
    # RAG Configuration
    RAG_CHUNK_SIZE = 500
    RAG_CHUNK_OVERLAP = 100
    RAG_TOP_K = 5
    
    # Safety Configuration
    HALLUCINATION_RISK_THRESHOLD = 0.6
    QUALITY_THRESHOLD = 0.7
    
    # Trusted Medical Sources
    VERIFIED_SOURCES = {
        "Mayo Clinic": "https://www.mayoclinic.org",
        "NIH": "https://www.nih.gov",
        "NHS": "https://www.nhs.uk",
        "CDC": "https://www.cdc.gov",
        "American Heart Association": "https://www.heart.org",
        "American Diabetes Association": "https://www.diabetes.org",
        "National Cancer Institute": "https://www.cancer.gov",
        "Medline Plus": "https://medlineplus.gov"
    }


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False


class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    DATABASE_URL = 'sqlite:///:memory:'


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False


def get_config(env=None):
    """Get configuration based on environment"""
    if env is None:
        env = os.getenv('FLASK_ENV', 'development')
    
    configs = {
        'development': DevelopmentConfig,
        'testing': TestingConfig,
        'production': ProductionConfig
    }
    
    return configs.get(env, DevelopmentConfig)
