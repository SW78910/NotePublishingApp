from datetime import timedelta
from redis import Redis
from typing import Optional, Union
import config
import ast


def request_is_limited(r: Redis, key: str, limit: int, period: timedelta) -> bool:
    """
    Checks to see limit has been reached for an email address.

    Args:
        r: (Redis) the Redis client
        key: (key) the key denoting the limit (usually an email address)
        limit: (int) the limit to be enforced
        period: (timedelta) the time for the rate limit to be enforced over

    Returns: True if the rate limit has been reached, False if not
    """
    if r.setnx(key, limit):
        r.expire(key, int(period.total_seconds()))
    bucket_val = r.get(key)
    print(f"Going into check: bucket_val: {int(bucket_val)}")
    if bucket_val and int(bucket_val) > 0:
        r.decrby(key, 1)
        bucket_val = r.get(key)
        print(f"After update: bucket_val: {int(bucket_val)}")
        return False
    return True


def is_email_rate_limited(email: str) -> bool:
    """
    Checks to see if the email has passed its rate limit.

    Args:
        email: (str) the email being checked to see if the rate has exceeded

    Returns: True if rate has exceeded, False if not
    """
    redis_client = Redis(host=config.EMAIL_REDIS_URL,
                         port=int(config.EMAIL_REDIS_PORT),
                         db=0)
    if request_is_limited(r=redis_client, key=email,
                          limit=int(config.EMAIL_RATE_LIMIT), period=timedelta(minutes=60)):
        return True
    return False


def is_in_production() -> bool:
    """
    Checks the environment to see if the server is in production.

    Returns: True if in production, False if not
    """
    prop_var: Optional[str] = config.PRODUCTION
    if prop_var is None:
        return False
    if prop_var.upper() == "TRUE":
        return True
    return False
