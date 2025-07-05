from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS "badge" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "name" VARCHAR(100) NOT NULL,
    "description" TEXT NOT NULL,
    "image_url" VARCHAR(255) NOT NULL
);
COMMENT ON TABLE "badge" IS 'Badges';
CREATE TABLE IF NOT EXISTS "categories" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "name" VARCHAR(100) NOT NULL,
    "source" VARCHAR(12) NOT NULL,
    "external_id" INT
);
COMMENT ON COLUMN "categories"."source" IS 'EXTERNAL_API: external_api\nCUSTOM: custom';
COMMENT ON TABLE "categories" IS 'Categories';
CREATE TABLE IF NOT EXISTS "difficulties" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "name" VARCHAR(100) NOT NULL,
    "xp_factor" DOUBLE PRECISION NOT NULL
);
COMMENT ON TABLE "difficulties" IS 'Difficultés';
CREATE TABLE IF NOT EXISTS "levels" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "name" VARCHAR(100) NOT NULL,
    "min_xp" INT NOT NULL,
    "max_xp" INT NOT NULL
);
COMMENT ON TABLE "levels" IS 'Niveaux de xp';
CREATE TABLE IF NOT EXISTS "users" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "email" VARCHAR(255) NOT NULL UNIQUE,
    "username" VARCHAR(100) NOT NULL UNIQUE,
    "password_hash" VARCHAR(255) NOT NULL,
    "created_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "is_active" BOOL NOT NULL DEFAULT True
);
COMMENT ON TABLE "users" IS 'Utilisateur candidat';
CREATE TABLE IF NOT EXISTS "user_badges" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "achieved_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "badge_id" INT NOT NULL REFERENCES "badge" ("id") ON DELETE CASCADE,
    "user_id" INT NOT NULL REFERENCES "users" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "user_best_scores" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "correct_answers" INT NOT NULL,
    "time_taken" DOUBLE PRECISION NOT NULL,
    "achieved_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "category_id" INT NOT NULL REFERENCES "categories" ("id") ON DELETE CASCADE,
    "difficulty_id" INT NOT NULL REFERENCES "difficulties" ("id") ON DELETE CASCADE,
    "user_id" INT NOT NULL REFERENCES "users" ("id") ON DELETE CASCADE,
    CONSTRAINT "uid_user_best_s_user_id_ff8d44" UNIQUE ("user_id", "category_id", "difficulty_id")
);
CREATE TABLE IF NOT EXISTS "user_quiz_attempts" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "correct_answers" INT NOT NULL DEFAULT 0,
    "time_taken_seconds" DOUBLE PRECISION NOT NULL,
    "xp_earned" DOUBLE PRECISION NOT NULL DEFAULT 0,
    "attempted_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "category_id" INT NOT NULL REFERENCES "categories" ("id") ON DELETE CASCADE,
    "difficulty_id" INT NOT NULL REFERENCES "difficulties" ("id") ON DELETE CASCADE,
    "user_id" INT NOT NULL REFERENCES "users" ("id") ON DELETE CASCADE
);
COMMENT ON TABLE "user_quiz_attempts" IS 'Tentatives de quiz par utilisateur';
CREATE TABLE IF NOT EXISTS "user_category_stats" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "total_quizzes" INT NOT NULL DEFAULT 0,
    "total_questions" INT NOT NULL DEFAULT 0,
    "total_correct_answers" INT NOT NULL DEFAULT 0,
    "total_xp" DOUBLE PRECISION NOT NULL DEFAULT 0,
    "total_time_spent" INT NOT NULL DEFAULT 0,
    "last_attempted_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "category_id" INT NOT NULL REFERENCES "categories" ("id") ON DELETE CASCADE,
    "difficulty_id" INT NOT NULL REFERENCES "difficulties" ("id") ON DELETE CASCADE,
    "level_id" INT NOT NULL REFERENCES "levels" ("id") ON DELETE CASCADE,
    "user_id" INT NOT NULL REFERENCES "users" ("id") ON DELETE CASCADE,
    CONSTRAINT "uid_user_catego_user_id_970f52" UNIQUE ("user_id", "category_id", "difficulty_id")
);
COMMENT ON TABLE "user_category_stats" IS 'Stats par catégorie pour le dashboard';
CREATE TABLE IF NOT EXISTS "aerich" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "version" VARCHAR(255) NOT NULL,
    "app" VARCHAR(100) NOT NULL,
    "content" JSONB NOT NULL
);"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        """
