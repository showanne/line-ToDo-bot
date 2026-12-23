from datetime import datetime

from sqlalchemy import Column, Integer, String, Text, DateTime

from core.database import Base, db_session


class ExampleItem(Base):
    __tablename__ = "example_items"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=False)
    title = Column(String, nullable=False)
    note = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


def add_example_item(user_id: str, title: str, note: str = ""):
    session = db_session()
    try:
        item = ExampleItem(user_id=user_id, title=title.strip(), note=note.strip() or None)
        session.add(item)
        session.commit()
        return item.id
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def list_example_items(user_id: str, limit: int = 20):
    session = db_session()
    try:
        return (
            session.query(ExampleItem)
            .filter(ExampleItem.user_id == user_id)
            .order_by(ExampleItem.created_at.desc())
            .limit(limit)
            .all()
        )
    finally:
        session.close()


def delete_example_item(user_id: str, item_id: int):
    session = db_session()
    try:
        item = (
            session.query(ExampleItem)
            .filter(ExampleItem.id == item_id, ExampleItem.user_id == user_id)
            .first()
        )
        if not item:
            return False
        session.delete(item)
        session.commit()
        return True
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
