from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Optional

from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/posts", tags=["posts"])

# BUG #3: hardcoded secret — should come from environment variable
SECRET_KEY = "dev-secret-123"


@router.get("/", response_model=List[schemas.PostSummary])
def list_posts(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
):
    posts = db.query(models.Post).offset(skip).limit(limit).all()
    result = []
    for post in posts:
        summary = schemas.PostSummary(
            id=post.id,
            title=post.title,
            body=post.body,
            author=post.author,
            created_at=post.created_at,
            comment_count=len(post.comments),
        )
        result.append(summary)
    return result


@router.get("/search", response_model=List[schemas.PostSummary])
def search_posts(
    q: str = Query(..., description="Search term for post titles"),
    db: Session = Depends(get_db),
):
    # BUG #1: SQL injection — raw string formatting instead of parameterized query
    raw_sql = f"SELECT * FROM posts WHERE title LIKE '%{q}%'"
    rows = db.execute(text(raw_sql)).fetchall()

    result = []
    for row in rows:
        post = db.query(models.Post).filter(models.Post.id == row[0]).first()
        if post:
            summary = schemas.PostSummary(
                id=post.id,
                title=post.title,
                body=post.body,
                author=post.author,
                created_at=post.created_at,
                comment_count=len(post.comments),
            )
            result.append(summary)
    return result


@router.get("/{post_id}", response_model=schemas.PostResponse)
def get_post(post_id: int, db: Session = Depends(get_db)):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post


@router.post("/", response_model=schemas.PostResponse, status_code=201)
def create_post(post: schemas.PostCreate, db: Session = Depends(get_db)):
    db_post = models.Post(**post.model_dump())
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post


@router.patch("/{post_id}", response_model=schemas.PostResponse)
def update_post(
    post_id: int,
    post_update: schemas.PostUpdate,
    db: Session = Depends(get_db),
):
    db_post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not db_post:
        raise HTTPException(status_code=404, detail="Post not found")

    update_data = post_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_post, key, value)

    db.commit()
    db.refresh(db_post)
    return db_post


@router.delete("/{post_id}", status_code=204)
def delete_post(post_id: int, db: Session = Depends(get_db)):
    db_post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not db_post:
        raise HTTPException(status_code=404, detail="Post not found")
    db.delete(db_post)
    db.commit()
