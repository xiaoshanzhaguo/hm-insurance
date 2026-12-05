from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete
from app.rag.models import ParentChunk


class ParentChunkRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def delete_by_product(self, product_id: int):
        # DELETE FROM parent_chunks WHERE product_id = 1
        await self.session.execute(
            delete(ParentChunk).where(ParentChunk.id == product_id)
        )

    def add_all(self, parent_chunks: list[ParentChunk]):
        self.session.add_all(parent_chunks)
