from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from loguru import logger

from app.config import get_settings
from app.models import User, UserCreate, Token, TokenData


class AuthService:
    """Service for user authentication and JWT management.
    
    All methods are static and async.
    """
    
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    @staticmethod
    async def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against a hash."""
        return AuthService.pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    async def get_password_hash(password: str) -> str:
        """Hash a password."""
        return AuthService.pwd_context.hash(password)
    
    @staticmethod
    async def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create a JWT access token."""
        settings = get_settings()
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(
            to_encode,
            settings.jwt_secret_key,
            algorithm=settings.jwt_algorithm
        )
        
        logger.info(f"Created JWT token for user: {data.get('sub')}")
        return encoded_jwt
    
    @staticmethod
    async def verify_token(token: str) -> Optional[TokenData]:
        """Verify and decode a JWT token."""
        settings = get_settings()
        
        try:
            payload = jwt.decode(
                token,
                settings.jwt_secret_key,
                algorithms=[settings.jwt_algorithm]
            )
            username: str = payload.get("sub")
            exp: int = payload.get("exp")
            
            if username is None:
                return None
            
            return TokenData(
                username=username,
                exp=datetime.fromtimestamp(exp) if exp else None
            )
        except JWTError as e:
            logger.error(f"JWT verification error: {e}")
            return None
    
    @staticmethod
    async def authenticate_user(username: str, password: str) -> Optional[User]:
        """Authenticate a user by username and password.
        
        Note: This is a placeholder. In production, query from database.
        """
        # TODO: Implement database query
        # For now, this is a mock implementation
        logger.warning("Using mock authentication - implement database query")
        return None
    
    @staticmethod
    async def create_user(user_create: UserCreate) -> User:
        """Create a new user.
        
        Note: This is a placeholder. In production, save to database.
        """
        # TODO: Implement database insertion
        logger.warning("Using mock user creation - implement database insertion")
        
        hashed_password = await AuthService.get_password_hash(user_create.password)
        
        # Mock user object
        user = User(
            id=1,
            email=user_create.email,
            username=user_create.username,
            is_active=True,
            created_at=datetime.now()
        )
        
        return user
