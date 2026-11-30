from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.product.models import Product
from app.modules.product.repository import ProductRepository


class ProductService:

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = ProductRepository(session)

    async def list_products(self, category: str | None = None) -> list[Product]:
        return await self.repository.query_by_category(category)

    async def list_candidates(self, categories: list[str], premium_min: Decimal | None, limit_per_category: int) -> list[Product]:
        candidate_products : list[Product] = []

        # dict.fromkeys(categories)作用: 对分类列表进行去重，同时保留原有顺序
        # dict.fromkeys() 是 Python 字典提供的一个方法，它可以根据传入的可迭代对象创建字典，默认将每个键对应的值设置为 None。
        for category in dict.fromkeys(categories):
            products = await self.repository.find_limited_by_category(
                category=category,
                premium_min=premium_min,
                limit=limit_per_category
            )
            # extend() 是 Python 列表提供的方法，用于将另一个可迭代对象中的所有元素逐个添加到当前列表末尾。
            candidate_products.extend(products)

        return candidate_products
