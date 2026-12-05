from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import models
import schemas
from database import engine, get_db
from fastapi.security import OAuth2PasswordRequestForm
import security
import auth

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# ----------------------- РЕГИСТРАЦИЯ И ЛОГИН -------------------------------

@app.post("/register", response_model=schemas.UserResponse)
def register_user(user_data: schemas.UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(models.User).filter(models.User.username == user_data.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Этот username уже занят")

    new_user = models.User(
        username=user_data.username,
        hash_password=security.hash_password(user_data.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@app.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == form_data.username).first()

    if not user or not security.verify_password(form_data.password, user.hash_password):
        raise HTTPException(status_code=401, detail="Неверный логин или пароль")

    access_token = security.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

# ----------------------- ЗАЩИЩЕННЫЕ ЗАДАЧИ (CRUD) ---------------------------

@app.post("/tasks", response_model=schemas.TaskResponse)
def create_task(
        task_data: schemas.TaskCreate,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(auth.get_current_user)
):
    new_task = models.Task(
        title=task_data.title,
        description=task_data.description,
        user_id=current_user.id
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task


@app.get("/tasks", response_model=list[schemas.TaskResponse])
def get_tasks(
        db: Session = Depends(get_db),
        current_user: models.User = Depends(auth.get_current_user)
):
    return db.query(models.Task).filter(models.Task.user_id == current_user.id).all()


@app.get("/tasks/{task_id}", response_model=schemas.TaskResponse)
def get_task(
        task_id: int,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(auth.get_current_user)
):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена!")

    # Проверка: чужая задача?
    if task.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Это не ваша задача!")
    return task


@app.put("/tasks/{task_id}", response_model=schemas.TaskResponse)
def update_task(
        task_id: int,
        task_data: schemas.TaskUpdate,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(auth.get_current_user)
):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена!")

    if task.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Это не ваша задача!")

    if task_data.title is not None:
        task.title = task_data.title
    if task_data.description is not None:
        task.description = task_data.description
    if task_data.is_completed is not None:
        task.is_completed = task_data.is_completed

    db.commit()
    db.refresh(task)
    return task


@app.delete("/tasks/{task_id}")
def delete_task(
        task_id: int,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(auth.get_current_user)
):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Такой задачи нет!")

    if task.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Это не ваша задача!")

    db.delete(task)
    db.commit()
    return {"message": f"Задача с id = {task_id} успешно удалена!"}
