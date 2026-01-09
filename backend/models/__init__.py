"""
数据库模型包
"""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .config import Config
from .document import Document
from .chapter import Chapter
from .generation_history import GenerationHistory
