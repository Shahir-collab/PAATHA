from fastapi import Query

async def get_pagination(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page")
) -> tuple[int, int]:
    """Dependency to get pagination parameters."""
    return page, page_size
