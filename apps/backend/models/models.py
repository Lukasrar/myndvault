from sqlalchemy import CheckConstraint, Column, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship

from database import Base


class Conversation(Base):
    # Maps this Python class to the "conversations" database table.
    __tablename__ = "conversations"

    # Unique identifier for each conversation.
    id = Column(Integer, primary_key=True, index=True)

    # Set the creation time automatically when a conversation is inserted.
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    # Lets Python access this conversation's messages as a collection.
    messages = relationship(
        "Message",
        # Connects this relationship to Message.conversation.
        back_populates="conversation",
        # Delete messages when their conversation is deleted or they are removed from it.
        cascade="all, delete-orphan",
        # Return messages in the order they were inserted.
        order_by="Message.id",
    )


class Message(Base):
    # Maps this Python class to the "messages" database table.
    __tablename__ = "messages"
    # Only allow these values in the role column.
    __table_args__ = (
        CheckConstraint("role IN ('user', 'assistant', 'system')", name="valid_message_role"),
    )

    # Unique identifier for each message.
    id = Column(Integer, primary_key=True, index=True)
    # Identifies which conversation this message belongs to.
    conversation_id = Column(
        Integer,
        # References the id column in the conversations table.
        ForeignKey("conversations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    # Identifies who sent the message: user, assistant, or system.
    role = Column(String(20), nullable=False)
    # Stores the message text, which may be longer than a short string.
    content = Column(Text, nullable=False)
    # Set the creation time automatically when a message is inserted.
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    # Lets Python access the conversation this message belongs to.
    conversation = relationship("Conversation", back_populates="messages")