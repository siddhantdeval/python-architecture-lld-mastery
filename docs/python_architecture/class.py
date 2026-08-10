from typing import Optional
from datetime import date
from uuid import uuid4
class UUIDMixin:
    """Mixin: Adds a UUID primary key."""
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)

    id: str = uuid4()

class TimestampMixin:
    """Mixin: Adds created_at and updated_at fields."""
    created_at: str = date.today().strftime("%Y-%m-%d")
    updated_at: str = date.today().strftime("%Y-%m-%d")

class SoftDeleteMixin:
    """Mixin: Adds soft-delete capability."""
    deleted_at: Optional[str] = None

    def soft_delete(self):
        self.deleted_at = date.today().strftime("%Y-%m-%d")

class User(UUIDMixin, TimestampMixin, SoftDeleteMixin):
    """Composes 3 mixins into a single model."""
    def __init__(self, email: str):
        self.email = email

usr = User("a@b.com")
print(usr)
print(f"{usr.email} \n {usr.id} \n {usr.created_at} \n {usr.updated_at} \n {usr.deleted_at}")
