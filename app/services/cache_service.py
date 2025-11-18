"""
Cache Service using Redis for session and data caching.
Provides fast access to frequently used data and session management.
"""
from typing import Optional, Any, Dict
import redis
import json
from loguru import logger
from datetime import timedelta

from app.core.config import settings


class CacheService:
    """
    Cache service for managing Redis operations.
    Handles session storage, verification state, and temporary data.
    """
    
    def __init__(self):
        """Initialize Redis client."""
        try:
            # Parse Redis URL
            self.client = redis.from_url(
                settings.REDIS_URL,
                decode_responses=True,
                max_connections=settings.REDIS_MAX_CONNECTIONS
            )
            
            # Test connection
            self.client.ping()
            
            logger.info("Cache Service initialized with Redis")
            
        except Exception as e:
            logger.error(f"Failed to initialize Cache Service: {e}")
            raise
    
    def set(
        self,
        key: str,
        value: Any,
        expire: Optional[int] = None
    ) -> bool:
        """
        Set value in cache.
        
        Args:
            key: Cache key
            value: Value to store (will be JSON serialized)
            expire: Optional expiration time in seconds
            
        Returns:
            True if successful
        """
        try:
            # Serialize value if it's not a string
            if not isinstance(value, str):
                value = json.dumps(value)
            
            if expire:
                self.client.setex(key, expire, value)
            else:
                self.client.set(key, value)
            
            return True
            
        except Exception as e:
            logger.error(f"Cache set failed for key {key}: {e}")
            return False
    
    def get(self, key: str, deserialize: bool = True) -> Optional[Any]:
        """
        Get value from cache.
        
        Args:
            key: Cache key
            deserialize: Whether to deserialize JSON
            
        Returns:
            Cached value or None
        """
        try:
            value = self.client.get(key)
            
            if value is None:
                return None
            
            if deserialize:
                try:
                    return json.loads(value)
                except json.JSONDecodeError:
                    return value
            
            return value
            
        except Exception as e:
            logger.error(f"Cache get failed for key {key}: {e}")
            return None
    
    def delete(self, key: str) -> bool:
        """
        Delete key from cache.
        
        Args:
            key: Cache key
            
        Returns:
            True if successful
        """
        try:
            self.client.delete(key)
            return True
            
        except Exception as e:
            logger.error(f"Cache delete failed for key {key}: {e}")
            return False
    
    def exists(self, key: str) -> bool:
        """
        Check if key exists in cache.
        
        Args:
            key: Cache key
            
        Returns:
            True if exists
        """
        try:
            return bool(self.client.exists(key))
        except Exception as e:
            logger.error(f"Cache exists check failed for key {key}: {e}")
            return False
    
    def set_hash(self, key: str, mapping: Dict[str, Any], expire: Optional[int] = None) -> bool:
        """
        Set hash (dictionary) in cache.
        
        Args:
            key: Cache key
            mapping: Dictionary to store
            expire: Optional expiration time in seconds
            
        Returns:
            True if successful
        """
        try:
            # Serialize dict values
            serialized_mapping = {
                k: json.dumps(v) if not isinstance(v, str) else v
                for k, v in mapping.items()
            }
            
            self.client.hset(key, mapping=serialized_mapping)
            
            if expire:
                self.client.expire(key, expire)
            
            return True
            
        except Exception as e:
            logger.error(f"Cache set_hash failed for key {key}: {e}")
            return False
    
    def get_hash(self, key: str, deserialize: bool = True) -> Optional[Dict[str, Any]]:
        """
        Get hash from cache.
        
        Args:
            key: Cache key
            deserialize: Whether to deserialize JSON values
            
        Returns:
            Dictionary or None
        """
        try:
            data = self.client.hgetall(key)
            
            if not data:
                return None
            
            if deserialize:
                return {
                    k: json.loads(v) if v and v[0] in ['{', '['] else v
                    for k, v in data.items()
                }
            
            return data
            
        except Exception as e:
            logger.error(f"Cache get_hash failed for key {key}: {e}")
            return None
    
    def increment(self, key: str, amount: int = 1) -> Optional[int]:
        """
        Increment value in cache.
        
        Args:
            key: Cache key
            amount: Amount to increment
            
        Returns:
            New value or None
        """
        try:
            return self.client.incrby(key, amount)
        except Exception as e:
            logger.error(f"Cache increment failed for key {key}: {e}")
            return None
    
    def set_session(
        self,
        session_id: str,
        data: Dict[str, Any],
        expire_minutes: Optional[int] = None
    ) -> bool:
        """
        Set session data.
        
        Args:
            session_id: Session identifier
            data: Session data
            expire_minutes: Optional expiration in minutes
            
        Returns:
            True if successful
        """
        key = f"session:{session_id}"
        expire = (expire_minutes or settings.SESSION_EXPIRE_MINUTES) * 60
        return self.set_hash(key, data, expire=expire)
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get session data.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session data or None
        """
        key = f"session:{session_id}"
        return self.get_hash(key)
    
    def update_session(
        self,
        session_id: str,
        data: Dict[str, Any]
    ) -> bool:
        """
        Update session data.
        
        Args:
            session_id: Session identifier
            data: Data to update
            
        Returns:
            True if successful
        """
        key = f"session:{session_id}"
        
        try:
            # Get existing session
            existing = self.get_session(session_id)
            
            if existing is None:
                return False
            
            # Update with new data
            existing.update(data)
            
            # Save back
            return self.set_session(session_id, existing)
            
        except Exception as e:
            logger.error(f"Session update failed for {session_id}: {e}")
            return False
    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if successful
        """
        key = f"session:{session_id}"
        return self.delete(key)
    
    def set_verification_state(
        self,
        verification_id: str,
        state: Dict[str, Any]
    ) -> bool:
        """
        Set verification state.
        
        Args:
            verification_id: Verification identifier
            state: Verification state data
            
        Returns:
            True if successful
        """
        key = f"verification:{verification_id}"
        expire = 3600  # 1 hour
        return self.set(key, state, expire=expire)
    
    def get_verification_state(self, verification_id: str) -> Optional[Dict[str, Any]]:
        """
        Get verification state.
        
        Args:
            verification_id: Verification identifier
            
        Returns:
            Verification state or None
        """
        key = f"verification:{verification_id}"
        return self.get(key)
    
    def clear_all(self) -> bool:
        """
        Clear all cache (use with caution!).
        
        Returns:
            True if successful
        """
        try:
            self.client.flushdb()
            logger.warning("All cache cleared")
            return True
        except Exception as e:
            logger.error(f"Cache clear failed: {e}")
            return False
    
    def health_check(self) -> bool:
        """
        Check Redis connection health.
        
        Returns:
            True if healthy
        """
        try:
            return self.client.ping()
        except Exception as e:
            logger.error(f"Redis health check failed: {e}")
            return False


# Singleton instance
cache_service = CacheService()
