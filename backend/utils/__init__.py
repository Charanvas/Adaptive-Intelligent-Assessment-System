# Import utility functions
from .db import get_db, init_db
from .jwt_utils import teacher_required

__all__ = ['get_db', 'init_db', 'teacher_required']