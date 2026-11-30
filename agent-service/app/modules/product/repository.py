from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .models import Product
# Decimal 是 Python decimal 模块提供的十进制数值类型，能够避免常见的二进制浮点数精度误差，适用于金额、保费和财务计算等对精度要求较高的场景。通常使用字符串进行初始化，例如 Decimal("0.1")。
# Decimal 是 高精度浮点数，没有精度损失。
from decimal import Decimal


class ProductRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def query_by_category(
        self,
        category: str | None = None
    ) -> list[Product]:
        # 1.动态组装条件
        # 1.1 产品必须是上架产品，status是active
        conditions = [Product.status == 'active']
        # 1.2 如果category不为空，添加分类查询的条件
        if category:
            conditions.append(Product.category == category)

        # 2.执行查询
        # scalars()：执行 SQL 查询，并将结果转换成只包含单个查询值的结果对象。
        # all()：从结果对象中取出所有剩余的数据，形成一个列表。
        result = await self.session.scalars(
            select(Product)
            .where(*conditions)
            .order_by(Product.id.asc())
        )

        # 3.返回结果
        return result.all()

    async def find_candidates(
        self,
        categories: list[str],  # ['life', 'medical']
        premium_min: Decimal | None,
        limit_per_category: int
    ) -> list[Product]:
        # 每个险种查limit_per_category条，所以先定义list，收集结果
        candidate_products : list[Product] = []

        # 利用dict去重，并保留调用方传入的险种顺序，然后遍历逐个查询
        # WHERE category = 'life' AND status = 'active' AND min_premium <= 5000
        for category in categories:
            conditions = [
                Product.status == 'active',
                Product.category == category
            ]
            if premium_min is not None:
                conditions.append(Product.min_premium <= premium_min)

            products = await self.session.scalars(
                select(Product)
                .where(*conditions)
                .order_by(
                    # .asc().nullslast()： 对指定字段进行升序排序，并将字段值为 NULL 的记录放在最后。
                    Product.min_premium.asc().nullslast(),
                    Product.id.asc()
                )
                .limit(limit_per_category)
            )
            # extend() 是 Python 列表提供的方法，用于将另一个可迭代对象中的所有元素逐个添加到当前列表末尾。
            candidate_products.extend(products.all())

        return candidate_products

