from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        ALTER TABLE user_quiz_attempts ALTER COLUMN time_taken_seconds TYPE DOUBLE PRECISION;
        """


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        ALTER TABLE user_quiz_attempts ALTER COLUMN time_taken_seconds TYPE INTEGER;
        """
