from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

from app.auth.security import create_access_token, decode_access_token, hash_password, verify_password
from app.core.config import USERS_FILE
from app.core.storage import read_json_file, write_json_file
from app.schemas.user import Token, UserCreate, UserResponse

router = APIRouter(prefix="/auth", tags=["Auth"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def _get_next_user_id(users: list[dict]) -> int:
    if not users:
        return 1
    return max(int(u.get("id", 0)) for u in users) + 1


def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    payload = decode_access_token(token)
    if not payload or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalide ou expiré.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    users = read_json_file(USERS_FILE, default=[])
    user = next((u for u in users if str(u.get("id")) == str(payload["sub"])), None)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Utilisateur introuvable.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate) -> dict:
    users = read_json_file(USERS_FILE, default=[])
    username_clean = user_in.username.strip()
    email_clean = user_in.email.strip().lower()

    if any(
        u.get("username", "").lower() == username_clean.lower()
        or u.get("email", "").lower() == email_clean
        for u in users
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cet utilisateur ou cet email existe déjà.",
        )

    new_user = {
        "id": _get_next_user_id(users),
        "username": username_clean,
        "email": email_clean,
        "hashed_password": hash_password(user_in.password),
    }
    users.append(new_user)
    write_json_file(USERS_FILE, users)
    return {
        "id": new_user["id"],
        "username": new_user["username"],
        "email": new_user["email"],
    }


@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()) -> dict:
    users = read_json_file(USERS_FILE, default=[])
    identifier = form_data.username.strip().lower()

    user = next(
        (
            u
            for u in users
            if u.get("username", "").lower() == identifier
            or u.get("email", "").lower() == identifier
        ),
        None,
    )
    if not user or not verify_password(form_data.password, user.get("hashed_password", "")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Identifiants incorrects.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(subject=user["id"])
    return {"access_token": access_token, "token_type": "bearer"}