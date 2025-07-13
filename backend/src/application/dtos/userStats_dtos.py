from typing import TypedDict


class UserStatsFilter(TypedDict, total=False):
    category_id: int
    difficulty_id: int
    level_id: int
