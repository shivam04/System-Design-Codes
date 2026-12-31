import redis.asyncio as redis

from app.config import settings

class RateLimiter:
    def __init__(self):

        self.redis = redis.Redis(
            host = settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            decode_responses=True
        )

        self.limit = settings.RATE_LIMIT
        self.window = settings.RATE_WINDOW_SECONDS

        self.lua_script = """
        local key = KEYS[1]

        local limit = tonumber(ARGV[1])
        local window = tonumber(ARGV[2])
        local request_id = ARGV[3]

        -- Get Redis server time in milliseconds
        local time = redis.call('TIME')

        local now = time[1] * 1000
                    + math.floor(time[2] / 1000)

        local window_start = now - window * 1000

        -- Remove expired requests
        redis.call(
            'ZREMRANGEBYSCORE',
            key,
            '-inf',
            window_start
        )

        -- Count existing requests
        local count = redis.call('ZCARD', key)

        if count >= limit then

            -- Find oldest request
            local oldest = redis.call(
                'ZRANGE',
                key,
                0,
                0,
                'WITHSCORES'
            )

            local retry_after = math.ceil(
                (tonumber(oldest[2]) + window * 1000 - now)
                / 1000
            )

            return {
                0,
                count,
                retry_after,
                limit - count
            }
        end

        -- Add current request
        redis.call(
            'ZADD',
            key,
            now,
            request_id
        )

        -- Expire key after window
        redis.call(
            'PEXPIRE',
            key,
            window * 1000
        )

        return {
            1,
            count + 1,
            0,
            limit - count - 1
        }
        """
    
    async def check(self, user_id: str):
        key = f"rate_limit:{user_id}"

        import uuid

        request_id = str(uuid.uuid4())

        result = await self.redis.eval(
            self.lua_script,
            1,
            key,
            self.limit,
            self.window,
            request_id
        )

        allowed = bool(result[0])
        current_count = int(result[1])
        retry_after = int(result[2])
        remaining = int(result[3])

        return {
            "allowed": allowed,
            "limit": self.limit,
            "remaining": remaining,
            "retry_after": retry_after,
            "current_count": current_count
        }
    
    async def close(self):
        await self.redis.aclose()

# Global instance
rate_limiter = RateLimiter()