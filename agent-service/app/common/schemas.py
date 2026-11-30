from typing import TypeVar, Generic
from pydantic import BaseModel, ConfigDict

# 数据校验的基类
class BaseSchema(BaseModel):
    # 可以让 BaseModel 校验字段时不仅可以基于dict获取属性，还可以基于类的字段来获取属性
    # 因此只要类A和类B的属性一样，就可以把类A的对象直接赋值给类B
    # 可以读取其他类对象中的同名属性，以实现对象转换
    model_config = ConfigDict(from_attributes=True)

# 定义一个通用泛型
# 1. 泛型（Generic）可以理解为：先定义一个通用的数据结构，但暂时不确定其中某个字段的具体数据类型，等实际使用时再指定。
# 2. 使用泛型，主要是为了让 PageResult 这个分页模型能够适用于不同的业务对象，而不需要为每个业务单独定义分页模型。
# 3. TypeVar 是 Type Variable 的缩写，表示类型变量。
#    - 普通变量用于保存具体的值, 而类型变量用于在类型声明中代表尚未确定的类型
#    - 这里的 T 将来可以代表：ProductResponse、UserResponse、OrderResponse、str、int
#    - 你可以暂时把 T 理解为一个数据类型的占位符。
T = TypeVar("T")

# Generic[T]: 声明当前类为泛型类
class PageResult(BaseSchema, Generic[T]):
    """通用分页结果"""

    items: list[T]
    page: int
    page_size: int
    total: int