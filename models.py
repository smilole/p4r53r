from sqlalchemy import Column, Integer, String, Text
from legacy.db import Base

class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True)
    chat_id = Column(String)
    chat_title = Column(String)
    text = Column(Text)
    lead_status = Column(String, default="normal")