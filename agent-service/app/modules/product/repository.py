from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .models import Product
# Decimal 是 Python decimal 模块提供的十进制数值类型，能够避免常见的二进制浮点数精度误差，适用于金额、保费和财务计算等对精度要求较高的场景。通常使用字符串进行初始化，例如 Decimal("0.1")。
from decimal import Decimal


class ProductRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def query_by_category(self, category: str | None = None) -> list[Product]:
        # 1.动态组装条件
        # 1.1 产品必须是上架产品，status是active
        conditions = [Product.status == 'active']
        # 1.2 如果category不为空，添加分类查询的条件
        if category:
            conditions.append(Product.category == category)

        # scalars()：执行 SQL 查询，并将结果转换成只包含单个查询值的结果对象。
        # all()：从结果对象中取出所有剩余的数据，形成一个列表。
        result = await self.session.scalars(
            select(Product)
            .where(*conditions)
            .order_by(Product.id.asc())
        )

        return result.all()

    async def find_limited_by_category(self, category: str, premium_min: Decimal | None, limit: int) -> list[Product]:
        conditions = [
            Product.status == 'active',
            Product.category == category
        ]
        if premium_min is not None:
            conditions.append(Product.min_premium < premium_min)

        products = await self.session.scalars(
            select(Product)
            .where(*conditions)
            .order_by(
                # .asc().nullslast()： 对指定字段进行升序排序，并将字段值为 NULL 的记录放在最后。
                Product.min_premium.asc().nullslast(),
                Product.id.asc()
            )
            .limit(limit)
        )

        return products.all()

