import uuid

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin, str_enum
from app.domain.enums import ChatMode
from sqlalchemy import Column, ForeignKey, Index, String, Table, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

chat_documents = Table(
    "chat_document",
    Base.metadata,
    Column(
        "chat_id", Uuid, ForeignKey("chats.id", ondelete="CASCADE"), primary_key=True
    ),
    Column(
        "document_id",
        Uuid,
        ForeignKey("documents.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Index("ix_chat_documents_document_id", "document_id"),
)


class Chat(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "chats"

    title: Mapped[str] = mapped_column(String(256), default="New chat")
    mode: Mapped[ChatMode] = mapped_column(
        str_enum(ChatMode, "chat_mode"), default=ChatMode.CLASSIC
    )

    messages: Mapped[list["Message"]] = relationship(
        back_populates="chat",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="raise",
        order_by="Message.created_at",
    )
    documents: Mapped[list["Document"]] = relationship(
        secondary=chat_documents, lazy="raise"
    )

    @property
    def document_ids(self) -> list[uuid.UUID]:
        return [d.id for d in self.documents]
