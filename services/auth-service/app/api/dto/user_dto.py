from pydantic import BaseModel, Field


class CreateUserDto(BaseModel):
    username: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=256)
    roles: list[str] = Field(default_factory=lambda: ["customer"])


class UpdateUserDto(BaseModel):
    username: str | None = Field(default=None, min_length=3, max_length=255)
    password: str | None = Field(default=None, min_length=8, max_length=256)
    roles: list[str] | None = None
    isActive: bool | None = None


class UserResponseDto(BaseModel):
    id: str
    username: str
    roles: list[str]
    isActive: bool
    createdAt: str
    updatedAt: str
