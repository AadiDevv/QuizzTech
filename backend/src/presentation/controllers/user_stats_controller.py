from application.usecases.userStats_usecase import UserStatsUseCase
from application.dtos.userStats_dtos import UserStatsResponseDTO
from typing import Optional, List

class UserStatsController:
    def __init__(self, user_stats_usecase: UserStatsUseCase):
        self.user_stats_usecase = user_stats_usecase

    async def get_user_stats(self, user_id: int, category_id: Optional[int] = None, difficulty_id: Optional[int] = None) -> Optional[UserStatsResponseDTO]:
        return await self.user_stats_usecase.get_user_stats(
            user_id, 
            category_id=category_id, 
            difficulty_id=difficulty_id
        )

    async def get_all_user_stats(self, user_id: int) -> List[UserStatsResponseDTO]:
        return await self.user_stats_usecase.get_all_user_stats(user_id)
    
    async def get_stats_for_all_users(self) -> List[UserStatsResponseDTO]:
        return await self.user_stats_usecase.get_stats_for_all_users()