"""Database base configuration"""

from sqlalchemy.orm import declarative_base

# Create declarative base
Base = declarative_base()

# Note: Models will import Base, so we don't import models here
# to avoid circular imports. Models are imported in main.py instead.
