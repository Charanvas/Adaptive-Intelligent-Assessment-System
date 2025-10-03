from datetime import datetime
from bson import ObjectId

class User:
    def __init__(self, email, password_hash, name, role='student'):
        self.email = email
        self.password_hash = password_hash
        self.name = name
        self.role = role  # 'student' or 'teacher'
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
    
    def to_dict(self):
        return {
            'email': self.email,
            'password_hash': self.password_hash,
            'name': self.name,
            'role': self.role,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    @staticmethod
    def from_dict(data):
        user = User(
            email=data['email'],
            password_hash=data['password_hash'],
            name=data['name'],
            role=data.get('role', 'student')
        )
        if 'created_at' in data:
            user.created_at = data['created_at']
        if 'updated_at' in data:
            user.updated_at = data['updated_at']
        return user