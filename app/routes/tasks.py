from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import asc, desc, or_
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.task import Task
from app.schemas.task import (
    PaginatedTaskResponse,
    TaskCreate,
    TaskResponse,
    TaskUpdate,
)

router = APIRouter(
    prefix="/api/v1/tasks",
    tags=["Tasks"],
)


@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db),
):
    new_task = Task(
        title=task.title,
        description=task.description,
        completed=task.completed,
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task


@router.get(
    "",
    response_model=PaginatedTaskResponse,
)
def get_tasks(
    completed: bool | None = None,
    search: str | None = Query(default=None, min_length=1, max_length=100),
    sort_by: Literal["id", "title", "completed"] = "id",
    sort_order: Literal["asc", "desc"] = "asc",
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Task)

    # Apply completion status filtering.
    if completed is not None:
        query = query.filter(Task.completed == completed)

    # Apply case-insensitive search to title and description.
    if search is not None:
        search_term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Task.title.ilike(search_term),
                Task.description.ilike(search_term),
            )
        )

    # Count matching records before pagination.
    total = query.count()

    # Select the requested database column.
    sort_column = {
        "id": Task.id,
        "title": Task.title,
        "completed": Task.completed,
    }[sort_by]

    # Select ascending or descending order.
    sort_direction = asc if sort_order == "asc" else desc

    # Always use a tuple of ordering expressions.
    if sort_by == "id":
        ordering = (sort_direction(sort_column),)
    else:
        ordering = (
            sort_direction(sort_column),
            asc(Task.id),
        )

    # Apply sorting before pagination.
    tasks = query.order_by(*ordering).offset(skip).limit(limit).all()

    return {
        "items": tasks,
        "total": total,
        "skip": skip,
        "limit": limit,
    }


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
):
    task = db.query(Task).filter(Task.id == task_id).first()

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    return task


@router.put(
    "/{task_id}",
    response_model=TaskResponse,
)
def update_task(
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
):
    task = db.query(Task).filter(Task.id == task_id).first()

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    task.title = task_data.title
    task.description = task_data.description
    task.completed = task_data.completed

    db.commit()
    db.refresh(task)

    return task


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
):
    task = db.query(Task).filter(Task.id == task_id).first()

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    db.delete(task)
    db.commit()

    return None
