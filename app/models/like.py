from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Like(Base):
    """поставить лайк на пост"""

    __tablename__ = "likes"
    __table_args__ = (
        UniqueConstraint("user_id", "tweet_id", name="uq_likes_user_tweet"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    tweet_id: Mapped[int] = mapped_column(
        ForeignKey("tweets.id", ondelete="CASCADE"), nullable=False, index=True
    )
