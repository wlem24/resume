# ============================================================
# auth_utils.py — Authentication Utilities + Auth Router
# ============================================================
# This file has TWO responsibilities:
#   1. UTILITY FUNCTIONS: password hashing, JWT creation/decoding
#   2. AUTH ROUTER: the /register, /login, and /me endpoints
#
# Why keep them together?
# In this project the auth utilities are only used by the auth
# router, so one file keeps things simple for learning purposes.
# Larger projects typically split these into separate files.
# ============================================================

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext

from config import get_settings
from schemas import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from store import get_user, save_user

# ----------------------------------------------------------
# Configuration
# ----------------------------------------------------------
settings = get_settings()
SECRET_KEY = settings.secret_key       # Used to sign and verify JWTs
ALGORITHM = "HS256"                    # HMAC-SHA256 — symmetric signing algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = 60       # Token is valid for 60 minutes

# ----------------------------------------------------------
# Password hashing
# ----------------------------------------------------------
# CryptContext manages the hashing algorithm.
# "bcrypt" is the industry standard for password storage — it is
# deliberately slow to make brute-force attacks very expensive.
# "deprecated='auto'" automatically upgrades old hashes if needed.
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ----------------------------------------------------------
# OAuth2 scheme
# ----------------------------------------------------------
# This tells FastAPI where to find the JWT token.
# It looks for:  Authorization: Bearer <token>  in the request header.
# tokenUrl="/auth/login" is shown in the Swagger UI Authorize button.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# ----------------------------------------------------------
# Create the router — endpoints are attached below
# ----------------------------------------------------------
router = APIRouter()


# ===========================================================
# UTILITY FUNCTIONS
# ===========================================================

def hash_password(password: str) -> str:
    """
    Convert a plain-text password into a bcrypt hash.

    Example:
        hash_password("mypassword123")
        → "$2b$12$KIX..."  (long random-looking string)

    RULE: Never store plain-text passwords. Always hash first.
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Check whether a plain-text password matches a stored bcrypt hash.

    bcrypt re-hashes the plain password with the same salt that was
    embedded in the stored hash and compares the results.

    Returns True if they match, False otherwise.
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(email: str) -> str:
    """
    Build and sign a JWT access token.

    The token payload contains:
      "sub"  → subject (the user's email — identifies who the token belongs to)
      "exp"  → expiry timestamp (when the token stops being valid)

    The token is signed with SECRET_KEY using ALGORITHM so the server
    can later verify that nobody tampered with it.
    """
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub": email,    # "sub" is a standard JWT claim meaning "subject"
        "exp": expire,   # "exp" is a standard JWT claim meaning "expires at"
    }
    # jwt.encode() returns the signed token string
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    """
    FastAPI dependency for PROTECTED routes.

    When a route uses  `Depends(get_current_user)`,  FastAPI will:
      1. Extract the Bearer token from the Authorization header
      2. Call this function with that token
      3. Inject the returned user dict into the route handler

    If anything is wrong (no token, expired, tampered, user deleted),
    it raises HTTP 401 Unauthorized so the route handler never runs.

    Usage in a route:
        @router.get("/me")
        def me(current_user: dict = Depends(get_current_user)):
            return current_user
    """
    # Prepare the error we'll raise if anything goes wrong.
    # We use a single generic message to avoid leaking information.
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        # Step 1: Decode and verify the JWT signature
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        # Step 2: Extract the email ("sub" claim) from the payload
        email: str | None = payload.get("sub")
        if email is None:
            raise credentials_exception

    except JWTError:
        # Catches expired tokens, bad signatures, malformed tokens, etc.
        raise credentials_exception

    # Step 3: Confirm the user still exists in our store
    # (They could have been deleted after the token was issued)
    user = get_user(email)
    if user is None:
        raise credentials_exception

    # Step 4: Return the user dict so the route can use it
    return user


# ===========================================================
# AUTH ENDPOINTS
# ===========================================================

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,  # 201 = Created (more specific than 200 OK)
    summary="Register a new user",
)
def register(request: RegisterRequest):
    """
    Create a new user account.

    Steps:
    1. Check the email is not already taken  → 400 if duplicate
    2. Hash the password with bcrypt         → never store plain text
    3. Save the user to the in-memory store
    4. Return the user info (without password)
    """
    # --- Duplicate email check ---
    if get_user(request.email) is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # --- Hash the password BEFORE saving ---
    # IMPORTANT: we pass the hash, not the raw password, to save_user.
    hashed_pw = hash_password(request.password)

    # --- Persist the new user ---
    save_user(request.email, hashed_pw, name=request.name, role="user")

    # --- Return user info (Pydantic will filter out hashed_password) ---
    return UserResponse(name=request.name, email=request.email, role="user")


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login and receive a JWT token",
)
def login(request: LoginRequest):
    """
    Authenticate a user and return a JWT access token.

    Steps:
    1. Look up the user by email                → 401 if not found
    2. Verify the submitted password vs the hash → 401 if wrong
    3. Generate and return a signed JWT token
    """
    user = get_user(request.email)

    # We check both conditions together and return the same error message
    # for both "user not found" and "wrong password".
    # This prevents attackers from learning which emails are registered.
    if user is None or not verify_password(request.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Generate the JWT token with the user's email as the subject
    access_token = create_access_token(user["email"])

    return TokenResponse(access_token=access_token, token_type="bearer")


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get the currently logged-in user",
)
def read_current_user(current_user: dict = Depends(get_current_user)):
    """
    Protected endpoint — returns the profile of the authenticated user.

    The `Depends(get_current_user)` means:
      - FastAPI will validate the JWT before this function runs
      - If the token is missing or invalid, a 401 is returned automatically
      - If valid, `current_user` is populated with the user dict from the store
    """
    return UserResponse(
        name=current_user.get("name"),
        email=current_user["email"],
        role=current_user["role"],
    )
