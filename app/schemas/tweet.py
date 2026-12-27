from pydantic import BaseModel, Field


class TweetCreate(BaseModel):
    """данные для создания поста"""

    tweet_data: str = Field(min_length=1)
    tweet_media_ids: list[int] = Field(default_factory=list)


class TweetCreateResponse(BaseModel):
    """ответ после создания поста"""

    result: bool = True
    tweet_id: int


class TweetDeleteResponse(BaseModel):
    """результат удаления поста"""

    result: bool = True


class TweetLikeResponse(BaseModel):
    """результат операции лайк"""

    result: bool = True


class TweetAuthor(BaseModel):
    """публичная информация об авторе"""

    id: int
    name: str


class TweetLike(BaseModel):
    """юзер который поставил лайк"""

    user_id: int
    name: str


class TweetFeedItem(BaseModel):
    """посты в ленте"""

    id: int
    content: str
    attachments: list[str] = Field(default_factory=list)
    author: TweetAuthor
    likes: list[TweetLike] = Field(default_factory=list)


class TweetFeedResponse(BaseModel):
    """api-ответ списка постов"""

    result: bool = True
    tweets: list[TweetFeedItem] = Field(default_factory=list)
