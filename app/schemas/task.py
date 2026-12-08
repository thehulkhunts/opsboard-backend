from pydantic import BaseModel, ConfigDict, Field


# Schema for creating a task.
class TaskCreate(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    completed: bool = False


# Schema for updating a task.
class TaskUpdate(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    completed: bool = False


# Schema for returning task information.
class TaskResponse(BaseModel):
    id: int
    title: str
    description: str | None
    completed: bool

    model_config = ConfigDict(from_attributes=True)


# Schema for returning paginated task information.
class PaginatedTaskResponse(BaseModel):
    items: list[TaskResponse]
    total: int
    skip: int
    limit: int
