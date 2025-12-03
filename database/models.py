from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import pytz

Base = declarative_base()


class User(Base):
    """Модель пользователя"""
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True, nullable=False, index=True)
    username = Column(String(100))
    first_name = Column(String(100))
    last_name = Column(String(100))
    language_code = Column(String(10), default='ru')
    created_at = Column(DateTime, default=lambda: datetime.now(pytz.UTC))
    is_active = Column(Boolean, default=True)
    currency = Column(String(10), default='RUB')
    monthly_budget = Column(Float, default=0.0)
    settings = Column(JSON, default=lambda: {"notifications": True, "theme": "light", "ai_assistant": True})

    # Relationships
    transactions = relationship("Transaction", back_populates="user", cascade="all, delete-orphan")
    categories = relationship("Category", back_populates="user", cascade="all, delete-orphan")
    families = relationship("FamilyMember", back_populates="user", cascade="all, delete-orphan")
    goals = relationship("Goal", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.id}, telegram_id={self.telegram_id})>"


class Transaction(Base):
    """Модель транзакции (доход/расход)"""
    __tablename__ = 'transactions'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    category_id = Column(Integer, ForeignKey('categories.id'))
    amount = Column(Float, nullable=False)
    currency = Column(String(10), default='RUB')
    description = Column(Text)
    transaction_type = Column(String(20), nullable=False)  # income/expense
    date = Column(DateTime, default=lambda: datetime.now(pytz.UTC), index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(pytz.UTC))
    is_recurring = Column(Boolean, default=False)
    recurring_frequency = Column(String(20))  # daily, weekly, monthly
    tags = Column(JSON, default=lambda: [])

    # Relationships
    user = relationship("User", back_populates="transactions")
    category = relationship("Category", back_populates="transactions")

    def __repr__(self):
        return f"<Transaction(id={self.id}, amount={self.amount}, type={self.transaction_type})>"


class Category(Base):
    """Модель категории"""
    __tablename__ = 'categories'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    name = Column(String(100), nullable=False)
    emoji = Column(String(10))
    category_type = Column(String(20), nullable=False)  # income/expense/both
    parent_id = Column(Integer, ForeignKey('categories.id'), nullable=True)
    budget_limit = Column(Float, default=0.0)
    color = Column(String(7))  # HEX цвет
    is_default = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(pytz.UTC))

    # Relationships
    user = relationship("User", back_populates="categories")
    transactions = relationship("Transaction", back_populates="category")
    children = relationship("Category", backref="parent", remote_side=[id])

    def __repr__(self):
        return f"<Category(id={self.id}, name={self.name})>"


class Family(Base):
    """Модель семьи"""
    __tablename__ = 'families'

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    created_by = Column(Integer, ForeignKey('users.id'), nullable=False)
    family_code = Column(String(10), unique=True, nullable=False)
    total_budget = Column(Float, default=0.0)
    currency = Column(String(10), default='RUB')
    created_at = Column(DateTime, default=lambda: datetime.now(pytz.UTC))
    settings = Column(JSON,
                      default=lambda: {"notifications": True, "approval_required": False, "auto_approve_amount": 10000})

    # Relationships
    members = relationship("FamilyMember", back_populates="family", cascade="all, delete-orphan")
    goals = relationship("Goal", back_populates="family", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Family(id={self.id}, name={self.name})>"


class FamilyMember(Base):
    """Модель участника семьи"""
    __tablename__ = 'family_members'

    id = Column(Integer, primary_key=True)
    family_id = Column(Integer, ForeignKey('families.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    role = Column(String(20), default='member')  # owner, admin, member
    joined_at = Column(DateTime, default=lambda: datetime.now(pytz.UTC))
    monthly_limit = Column(Float, default=0.0)
    permissions = Column(JSON, default=lambda: {"can_add": True, "can_edit": True, "can_view": True})

    # Relationships
    family = relationship("Family", back_populates="members")
    user = relationship("User", back_populates="families")

    def __repr__(self):
        return f"<FamilyMember(family_id={self.family_id}, user_id={self.user_id}, role={self.role})>"


class Goal(Base):
    """Модель финансовой цели"""
    __tablename__ = 'goals'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    family_id = Column(Integer, ForeignKey('families.id'), nullable=True)
    name = Column(String(200), nullable=False)
    target_amount = Column(Float, nullable=False)
    current_amount = Column(Float, default=0.0)
    currency = Column(String(10), default='RUB')
    deadline = Column(DateTime)
    created_at = Column(DateTime, default=lambda: datetime.now(pytz.UTC))
    is_completed = Column(Boolean, default=False)
    completed_at = Column(DateTime, nullable=True)
    category = Column(String(100))
    icon = Column(String(10), default='🎯')
    color = Column(String(7), default='#4ECDC4')

    # Relationships
    user = relationship("User", back_populates="goals")
    family = relationship("Family", back_populates="goals")

    def __repr__(self):
        return f"<Goal(id={self.id}, name={self.name}, target={self.target_amount})>"