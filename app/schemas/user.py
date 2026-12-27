from pydantic import BaseModel, ConfigDict, Field


class UserShort(BaseModel):
    """краткое инфо о юзере"""

    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str


class UserProfile(UserShort):
    """профиль юзера с подписками"""

    followers: list[UserShort] = Field(default_factory=list)
    following: list[UserShort] = Field(default_factory=list)


class UserProfileResponse(BaseModel):
    """api-ответ с инфо о профиле"""

    result: bool = True
    user: UserProfile


class OperationResponse(BaseModel):
    """результат успешной операции"""

    result: bool = True
