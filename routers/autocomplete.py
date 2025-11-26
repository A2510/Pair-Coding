from fastapi import APIRouter
from schemas import AutocompleteRequest, AutocompleteResponse
from services.autocomplete_service import AutocompleteService

router = APIRouter(prefix="/autocomplete", tags=["autocomplete"])


@router.post("/", response_model=AutocompleteResponse)
async def get_autocomplete(request: AutocompleteRequest):
    """
    Get AI-style autocomplete suggestions (mocked)
    
    Args:
        request: Contains code, cursor position, and language
        
    Returns:
        AutocompleteResponse with suggestion and confidence score
    """
    suggestion = AutocompleteService.get_autocomplete_suggestion(
        code=request.code,
        cursor_position=request.cursorPosition,
        language=request.language
    )
    
    return AutocompleteResponse(
        suggestion=suggestion,
        confidence=0.85  # Mocked confidence score
    )
