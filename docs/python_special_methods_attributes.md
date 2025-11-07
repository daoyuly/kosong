# Python 特殊方法和属性完整指南

## 概述

Python 中的特殊方法和属性（也称为 "dunder" 方法，即双下划线方法）是 Python 数据模型的核心。它们允许你自定义对象的行为，使其与 Python 的内置功能无缝集成。

## 一、特殊属性（Special Attributes）

### 1. 类型和类信息

#### `__annotations__`
**类型**: 字典  
**作用**: 存储类的类型注解信息  
**调用时机**: 类定义时自动创建  
**示例**:
```python
class Message(BaseModel):
    content: str | list[ContentPart]

# Message.__annotations__ = {
#     'content': str | list[ContentPart]
# }
```

#### `__class__`
**类型**: 类对象  
**作用**: 获取实例的类  
**调用时机**: 访问时  
**示例**:
```python
message = Message(role='user', content='test')
message.__class__  # <class 'Message'>
message.__class__.__name__  # 'Message'
```

#### `__name__`
**类型**: 字符串  
**作用**: 获取类的名称  
**调用时机**: 访问时  
**示例**:
```python
Message.__name__  # 'Message'
```

#### `__qualname__`
**类型**: 字符串  
**作用**: 获取类的限定名称（包含嵌套路径）  
**调用时机**: 访问时  
**示例**:
```python
Message.__qualname__  # 'Message'
# 对于嵌套类: 'OuterClass.InnerClass'
```

#### `__module__`
**类型**: 字符串  
**作用**: 获取类所在的模块名  
**调用时机**: 访问时  
**示例**:
```python
Message.__module__  # 'kosong.base.message'
```

#### `__dict__`
**类型**: 字典  
**作用**: 存储对象的属性字典  
**调用时机**: 访问时  
**示例**:
```python
message.__dict__  # {'role': 'user', 'content': 'test', ...}
```

#### `__bases__`
**类型**: 元组  
**作用**: 获取类的基类元组  
**调用时机**: 访问时  
**示例**:
```python
Message.__bases__  # (<class 'pydantic.BaseModel'>,)
```

#### `__mro__`
**类型**: 元组  
**作用**: 获取方法解析顺序（Method Resolution Order）  
**调用时机**: 访问时  
**示例**:
```python
Message.__mro__  # (<class 'Message'>, <class 'BaseModel'>, ...)
```

### 2. 文档和元数据

#### `__doc__`
**类型**: 字符串  
**作用**: 存储类的文档字符串  
**调用时机**: 访问时  
**示例**:
```python
class Message(BaseModel):
    """A message in a conversation."""
    pass

Message.__doc__  # 'A message in a conversation.'
```

#### `__file__`
**类型**: 字符串  
**作用**: 获取模块的文件路径  
**调用时机**: 访问时  
**示例**:
```python
import kosong.base.message
kosong.base.message.__file__  # '/path/to/message.py'
```

## 二、对象创建和初始化

### `__new__`
**调用时机**: 实例化时，在 `__init__` 之前  
**作用**: 创建实例对象  
**签名**:
```python
def __new__(cls, *args, **kwargs):
    instance = super().__new__(cls)
    return instance
```

**在你的代码中**:
```python
# JsonlLinearStorage 使用 __del__ 清理资源
def __del__(self):
    if self._file:
        self._file.close()
```

### `__init__`
**调用时机**: 实例化时，在 `__new__` 之后  
**作用**: 初始化实例属性  
**签名**:
```python
def __init__(self, *args, **kwargs):
    # 初始化实例属性
    pass
```

**在你的代码中**:
```python
# SimpleToolset.__init__
def __init__(self, tools: Iterable[ToolType] | None = None):
    self._tool_dict = {}
    if tools:
        for tool in tools:
            self += tool
```

### `__del__`
**调用时机**: 对象销毁时（垃圾回收）  
**作用**: 清理资源  
**签名**:
```python
def __del__(self):
    # 清理资源
    pass
```

**在你的代码中**:
```113:115:src/kosong/context/linear.py
def __del__(self):
    if self._file:
        self._file.close()
```

### `__init_subclass__`
**调用时机**: 子类定义时（Class Definition Time）  
**作用**: 在子类定义时执行初始化逻辑  
**签名**:
```python
def __init_subclass__(cls, **kwargs):
    super().__init_subclass__(**kwargs)
    # 子类初始化逻辑
```

**在你的代码中**:
```22:33:src/kosong/base/message.py
def __init_subclass__(cls, **kwargs: Any) -> None:
    super().__init_subclass__(**kwargs)

    invalid_subclass_error_msg = (
        f"ContentPart subclass {cls.__name__} must have a `type` field of type `str`"
    )

    type_value = getattr(cls, "type", None)
    if type_value is None or not isinstance(type_value, str):
        raise ValueError(invalid_subclass_error_msg)

    cls.__content_part_registry[type_value] = cls
```

## 三、字符串表示

### `__str__`
**调用时机**: `str(obj)` 或 `print(obj)` 时  
**作用**: 返回用户友好的字符串表示  
**签名**:
```python
def __str__(self) -> str:
    return "用户友好的字符串"
```

### `__repr__`
**调用时机**: `repr(obj)` 或交互式解释器显示时  
**作用**: 返回开发者友好的字符串表示  
**签名**:
```python
def __repr__(self) -> str:
    return "开发者友好的字符串"
```

### `__format__`
**调用时机**: `format(obj, spec)` 或 `f"{obj:spec}"` 时  
**作用**: 自定义格式化表示  
**签名**:
```python
def __format__(self, format_spec: str) -> str:
    return "格式化后的字符串"
```

## 四、比较和哈希

### `__eq__`
**调用时机**: `obj1 == obj2` 时  
**作用**: 相等比较  
**签名**:
```python
def __eq__(self, other) -> bool:
    return self.value == other.value
```

### `__ne__`
**调用时机**: `obj1 != obj2` 时  
**作用**: 不等比较  
**签名**:
```python
def __ne__(self, other) -> bool:
    return not self.__eq__(other)
```

### `__lt__`, `__le__`, `__gt__`, `__ge__`
**调用时机**: `<`, `<=`, `>`, `>=` 时  
**作用**: 大小比较  
**签名**:
```python
def __lt__(self, other) -> bool:
    return self.value < other.value
```

### `__hash__`
**调用时机**: `hash(obj)` 或作为字典键时  
**作用**: 返回对象的哈希值  
**签名**:
```python
def __hash__(self) -> int:
    return hash((self.field1, self.field2))
```

## 五、属性访问

### `__getattr__`
**调用时机**: 访问不存在的属性时  
**作用**: 获取不存在的属性  
**签名**:
```python
def __getattr__(self, name: str):
    return self._fallback[name]
```

### `__getattribute__`
**调用时机**: 访问任何属性时（包括存在的）  
**作用**: 获取所有属性访问  
**签名**:
```python
def __getattribute__(self, name: str):
    return super().__getattribute__(name)
```

### `__setattr__`
**调用时机**: 设置属性时  
**作用**: 设置属性  
**签名**:
```python
def __setattr__(self, name: str, value):
    super().__setattr__(name, value)
```

### `__delattr__`
**调用时机**: 删除属性时  
**作用**: 删除属性  
**签名**:
```python
def __delattr__(self, name: str):
    super().__delattr__(name)
```

### `__dir__`
**调用时机**: `dir(obj)` 时  
**作用**: 列出对象的属性  
**签名**:
```python
def __dir__(self) -> list[str]:
    return ['attr1', 'attr2', ...]
```

## 六、容器和迭代

### `__len__`
**调用时机**: `len(obj)` 时  
**作用**: 返回对象的长度  
**签名**:
```python
def __len__(self) -> int:
    return len(self._items)
```

### `__getitem__`
**调用时机**: `obj[key]` 时  
**作用**: 获取元素  
**签名**:
```python
def __getitem__(self, key):
    return self._items[key]
```

### `__setitem__`
**调用时机**: `obj[key] = value` 时  
**作用**: 设置元素  
**签名**:
```python
def __setitem__(self, key, value):
    self._items[key] = value
```

### `__delitem__`
**调用时机**: `del obj[key]` 时  
**作用**: 删除元素  
**签名**:
```python
def __delitem__(self, key):
    del self._items[key]
```

### `__iter__`
**调用时机**: `iter(obj)` 或 `for item in obj` 时  
**作用**: 返回迭代器  
**签名**:
```python
def __iter__(self):
    return iter(self._items)
```

### `__next__`
**调用时机**: `next(iterator)` 时  
**作用**: 返回下一个元素  
**签名**:
```python
def __next__(self):
    if self._index >= len(self._items):
        raise StopIteration
    item = self._items[self._index]
    self._index += 1
    return item
```

### `__contains__`
**调用时机**: `item in obj` 时  
**作用**: 包含检查  
**签名**:
```python
def __contains__(self, item) -> bool:
    return item in self._items
```

## 七、异步迭代

### `__aiter__`
**调用时机**: `async for item in obj` 时  
**作用**: 返回异步迭代器  
**签名**:
```python
def __aiter__(self) -> AsyncIterator:
    return self
```

**在你的代码中**:
```44:45:src/kosong/chat_provider/mock.py
def __aiter__(self) -> AsyncIterator[StreamedMessagePart]:
    return self
```

### `__anext__`
**调用时机**: `async for` 循环的每次迭代时  
**作用**: 返回下一个异步元素  
**签名**:
```python
async def __anext__(self):
    if self._index >= len(self._items):
        raise StopAsyncIteration
    item = self._items[self._index]
    self._index += 1
    return item
```

**在你的代码中**:
```47:48:src/kosong/chat_provider/mock.py
async def __anext__(self) -> StreamedMessagePart:
    return await self._iter.__anext__()
```

## 八、运算符重载

### 算术运算符

#### `__add__`, `__sub__`, `__mul__`, `__truediv__`, `__mod__`, `__pow__`
**调用时机**: `+`, `-`, `*`, `/`, `%`, `**` 时  
**作用**: 算术运算  
**签名**:
```python
def __add__(self, other):
    return self.value + other.value
```

#### `__iadd__`, `__isub__`, `__imul__`, `__itruediv__`, `__imod__`, `__ipow__`
**调用时机**: `+=`, `-=`, `*=`, `/=`, `%=`, `**=` 时  
**作用**: 就地算术运算  
**签名**:
```python
def __iadd__(self, other):
    self.value += other.value
    return self
```

**在你的代码中**:
```46:54:src/kosong/tooling/simple.py
def __iadd__(self, tool: ToolType) -> Self:
    return_annotation = inspect.signature(tool.__call__).return_annotation
    if return_annotation is not ToolReturnType:
        raise TypeError(
            f"Expected tool `{tool.name}` to return `ToolReturnType`, "
            f"but got `{return_annotation}`"
        )
    self._tool_dict[tool.name] = tool
    return self
```

#### `__radd__`, `__rsub__`, `__rmul__`, `__rtruediv__`, `__rmod__`, `__rpow__`
**调用时机**: 右操作数不支持运算时  
**作用**: 反向算术运算  
**签名**:
```python
def __radd__(self, other):
    return other + self.value
```

### 位运算符

#### `__and__`, `__or__`, `__xor__`, `__lshift__`, `__rshift__`
**调用时机**: `&`, `|`, `^`, `<<`, `>>` 时  
**作用**: 位运算  
**签名**:
```python
def __and__(self, other):
    return self.value & other.value
```

## 九、调用和上下文

### `__call__`
**调用时机**: `obj()` 时  
**作用**: 使对象可调用  
**签名**:
```python
def __call__(self, *args, **kwargs):
    return self._execute(*args, **kwargs)
```

**在你的代码中**:
```89:90:src/kosong/tooling/__init__.py
@abstractmethod
async def __call__(self, *args: Any, **kwargs: Any) -> ToolReturnType: ...
```

### `__enter__` 和 `__exit__`
**调用时机**: `with obj:` 时  
**作用**: 上下文管理器  
**签名**:
```python
def __enter__(self):
    return self

def __exit__(self, exc_type, exc_val, exc_tb):
    # 清理资源
    return False  # 不抑制异常
```

### `__await__`
**调用时机**: `await obj` 时  
**作用**: 使对象可等待  
**签名**:
```python
def __await__(self):
    return self._coro.__await__()
```

## 十、描述符

### `__get__`
**调用时机**: 访问描述符属性时  
**作用**: 获取描述符值  
**签名**:
```python
def __get__(self, instance, owner):
    if instance is None:
        return self
    return self._value
```

### `__set__`
**调用时机**: 设置描述符属性时  
**作用**: 设置描述符值  
**签名**:
```python
def __set__(self, instance, value):
    self._value = value
```

### `__delete__`
**调用时机**: 删除描述符属性时  
**作用**: 删除描述符值  
**签名**:
```python
def __delete__(self, instance):
    del self._value
```

## 十一、类型检查

### `__instancecheck__`
**调用时机**: `isinstance(obj, cls)` 时  
**作用**: 自定义 isinstance 检查  
**签名**:
```python
@classmethod
def __instancecheck__(cls, instance):
    return isinstance(instance, cls._target)
```

### `__subclasscheck__`
**调用时机**: `issubclass(sub, cls)` 时  
**作用**: 自定义 issubclass 检查  
**签名**:
```python
@classmethod
def __subclasscheck__(cls, subclass):
    return issubclass(subclass, cls._target)
```

## 十二、Pydantic 特殊方法

### `__get_pydantic_core_schema__`
**调用时机**: 模型类定义时（Model Class Definition Time）  
**作用**: 生成 Pydantic 验证模式  
**签名**:
```python
@classmethod
def __get_pydantic_core_schema__(cls, source_type, handler):
    return core_schema.no_info_plain_validator_function(validate_func)
```

**在你的代码中**:
```35:60:src/kosong/base/message.py
@classmethod
def __get_pydantic_core_schema__(
    cls, source_type: Any, handler: GetCoreSchemaHandler
) -> core_schema.CoreSchema:
    # If we're dealing with the base ContentPart class, use custom validation
    if cls.__name__ == "ContentPart":

        def validate_content_part(value: Any) -> Any:
            # if it's already an instance of a ContentPart subclass, return it
            if hasattr(value, "__class__") and issubclass(value.__class__, cls):
                return value

            # if it's a dict with a type field, dispatch to the appropriate subclass
            if isinstance(value, dict) and "type" in value:
                type_value: Any | None = cast(dict[str, Any], value).get("type")
                if not isinstance(type_value, str):
                    raise ValueError(f"Cannot validate {value} as ContentPart")
                target_class = cls.__content_part_registry[type_value]
                return target_class.model_validate(value)

            raise ValueError(f"Cannot validate {value} as ContentPart")

        return core_schema.no_info_plain_validator_function(validate_content_part)

    # for subclasses, use the default schema
    return handler(source_type)
```

## 十三、在你的代码中的使用总结

### 使用的特殊属性
- `__annotations__`: 类型注解（Pydantic 自动使用）
- `__class__`: 获取实例的类
- `__name__`: 获取类名
- `__dict__`: 对象的属性字典

### 使用的特殊方法
- `__init__`: 初始化实例
- `__del__`: 清理资源（JsonlLinearStorage）
- `__init_subclass__`: 子类初始化（ContentPart）
- `__get_pydantic_core_schema__`: Pydantic 验证模式（ContentPart）
- `__iadd__` 和 `__add__`: 运算符重载（SimpleToolset）
- `__call__`: 可调用对象（CallableTool）
- `__aiter__` 和 `__anext__`: 异步迭代（MockStreamedMessage）

## 十四、总结

### 关键要点

1. **特殊属性**：以双下划线开头和结尾，存储对象的元数据
2. **特殊方法**：以双下划线开头和结尾，自定义对象行为
3. **调用时机**：不同的方法在不同的时机被调用
4. **返回值**：某些方法必须返回特定类型的值

### 使用建议

- **了解调用时机**：理解每个方法的调用时机很重要
- **遵循约定**：遵循 Python 数据模型的约定
- **文档说明**：在代码中说明为什么使用特殊方法
- **测试覆盖**：确保特殊方法的行为正确

### 参考资源

- [Python 数据模型](https://docs.python.org/3/reference/datamodel.html)
- [Pydantic 文档](https://docs.pydantic.dev/)
- [Python 特殊方法指南](https://docs.python.org/3/reference/datamodel.html#special-method-names)

