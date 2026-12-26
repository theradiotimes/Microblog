from sqlalchemy import CheckConstraint, UniqueConstraint

from app.core.database import Base
from app.models.follow import Follow
from app.models.like import Like
from app.models.media import Media
from app.models.tweet import Tweet
from app.models.user import User


def test_all_tables_registered() -> None:
    """все таблицы есть в метадата"""
    model_tables = {
        User.__tablename__,
        Tweet.__tablename__,
        Media.__tablename__,
        Like.__tablename__,
        Follow.__tablename__,
    }
    assert model_tables == set(Base.metadata.tables)


def test_like_unique_constraint() -> None:
    """повторная попытка лайка зарезана на уровне БД"""
    table = Base.metadata.tables["likes"]
    constraints = {
        constraint.name
        for constraint in table.constraints
        if isinstance(constraint, UniqueConstraint)
    }
    assert "uq_likes_user_tweet" in constraints


def test_follow_constraints() -> None:
    """повторная подписка и подписка НА СЕБЯ запрещены на уровне БД"""
    table = Base.metadata.tables["follows"]
    unique_constraints = {
        constraint.name
        for constraint in table.constraints
        if isinstance(constraint, UniqueConstraint)
    }
    check_constraints = {
        constraint.name
        for constraint in table.constraints
        if isinstance(constraint, CheckConstraint)
    }
    assert "uq_follows_follower_following" in unique_constraints
    assert "ck_follows_no_self_follow" in check_constraints


def test_media_can_be_unattached() -> None:
    """создание медиа разрешено до публикации"""
    table = Base.metadata.tables["media"]
    assert table.c.tweet_id.nullable is True
    assert table.c.uploader_id.nullable is False
