from pydantic import BaseModel
from typing import Optional, List

class DeleteStatsResponse(BaseModel):
    """Schéma de réponse pour la suppression de statistiques"""
    success: bool
    message: str
    deleted_count: int
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Suppression de 3 statistique(s) (IDs: 1, 2, 3) réussie.",
                "deleted_count": 3
            }
        }

class DeleteStatsRequest(BaseModel):
    """Schéma de requête pour la suppression de statistiques (paramètres de query)"""
    category_id: Optional[int] = None
    difficulty_id: Optional[int] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "category_id": 1,
                "difficulty_id": 2
            }
        }

class DeleteCategoriesRequest(BaseModel):
    """Schéma de requête pour la suppression de catégories"""
    category_names: List[str]
    
    class Config:
        json_schema_extra = {
            "example": {
                "category_names": ["Linux", "Programming", "Science"]
            }
        }

class DeleteDifficultiesRequest(BaseModel):
    """Schéma de requête pour la suppression de difficultés"""
    difficulty_names: List[str]
    
    class Config:
        json_schema_extra = {
            "example": {
                "difficulty_names": ["Easy", "Medium", "Hard"]
            }
        }