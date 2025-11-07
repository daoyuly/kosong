# Python 高级特性与 Pydantic 应用考试题目

## 考试说明

- **考试时间**: 90 分钟
- **总分**: 100 分
- **题型**: 选择题、简答题、代码分析题、应用题
- **要求**: 请独立完成，不要查阅文档

---

## 第一部分：选择题（每题 2 分，共 20 分）

### 1. 关于 `__init_subclass__` 的调用时机，以下哪个说法是正确的？

A. 在实例化时调用  
B. 在子类定义时调用  
C. 在调用 `super().__init__()` 时调用  
D. 在访问类属性时调用

### 2. `asyncio.to_thread()` 的主要作用是？

A. 创建一个新线程  
B. 在线程池中执行同步阻塞函数，避免阻塞事件循环  
C. 将异步函数转换为同步函数  
D. 管理线程生命周期

### 3. 关于 `__get_pydantic_core_schema__` 的调用时机，以下哪个说法是正确的？

A. 在实例化时调用  
B. 在模型类定义时调用  
C. 在序列化时调用  
D. 在验证时调用

### 4. 在 `SimpleToolset` 中，`self += tool` 会调用哪个方法？

A. `__add__`  
B. `__iadd__`  
C. `__radd__`  
D. `__setattr__`

### 5. 元类的 `__new__` 方法的第一个参数 `cls` 代表什么？

A. 实例对象  
B. 元类本身  
C. 被创建的类  
D. 基类

### 6. 关于 `__new__` 和 `__init__` 的调用顺序，以下哪个是正确的？

A. `__init__` 先调用，`__new__` 后调用  
B. `__new__` 先调用，`__init__` 后调用  
C. 两者同时调用  
D. 调用顺序不确定

### 7. 在 `JsonlLinearStorage` 中，`__del__` 方法的主要作用是？

A. 初始化存储  
B. 清理资源（关闭文件）  
C. 验证数据  
D. 序列化数据

### 8. `__annotations__` 存储的是什么？

A. 类的文档字符串  
B. 类的类型注解信息  
C. 类的属性值  
D. 类的方法列表

### 9. 关于 `__aiter__` 和 `__anext__`，以下哪个说法是正确的？

A. 用于同步迭代  
B. 用于异步迭代  
C. 用于属性访问  
D. 用于运算符重载

### 10. 在 Pydantic 中，`__get_pydantic_core_schema__` 的返回值类型是什么？

A. `dict`  
B. `str`  
C. `core_schema.CoreSchema`  
D. `type`

---

## 第二部分：简答题（每题 5 分，共 30 分）

### 11. 请解释 `__init_subclass__` 和 `__init__` 的区别，包括调用时机和用途。（5 分）

### 12. 请说明 `asyncio.to_thread()` 的工作原理，以及为什么在文件 I/O 操作中使用它。（5 分）

### 13. 请解释 `__iadd__` 和 `__add__` 的区别，并说明在 `SimpleToolset` 中为什么使用 `__iadd__`。（5 分）

### 14. 请说明 `__get_pydantic_core_schema__` 在 Pydantic 中的作用，以及它如何实现多态分发。（5 分）

### 15. 请解释元类的 `__new__` 和实例的 `__new__` 的区别，包括参数和调用时机。（5 分）

### 16. 请说明在 `JsonlLinearStorage` 中，为什么 `append_message` 方法存在数据一致性问题，以及如何修复。（5 分）

---

## 第三部分：代码分析题（每题 10 分，共 30 分）

### 17. 分析以下代码，说明执行流程和每个步骤的作用。（10 分）

```python
class ContentPart(BaseModel, ABC):
    __content_part_registry: ClassVar[dict[str, type["ContentPart"]]] = {}
    
    type: str
    
    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        type_value = getattr(cls, "type", None)
        if type_value is None or not isinstance(type_value, str):
            raise ValueError(f"ContentPart subclass {cls.__name__} must have a `type` field")
        cls.__content_part_registry[type_value] = cls
    
    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler):
        if cls.__name__ == "ContentPart":
            def validate(value: Any) -> Any:
                if isinstance(value, dict) and "type" in value:
                    target_class = cls.__content_part_registry[value["type"]]
                    return target_class.model_validate(value)
                raise ValueError(f"Cannot validate {value} as ContentPart")
            return core_schema.no_info_plain_validator_function(validate)
        return handler(source_type)

class TextPart(ContentPart):
    type: str = "text"
    text: str

class Message(BaseModel):
    content: list[ContentPart]
```

**问题**：
1. 当定义 `TextPart` 类时，哪些方法会被调用？调用顺序是什么？
2. 当定义 `Message` 类时，哪些方法会被调用？调用顺序是什么？
3. 当创建 `Message` 实例时，验证流程是什么？

### 18. 分析以下代码，找出潜在问题并说明原因。（10 分）

```python
class JsonlLinearStorage:
    def __init__(self, path: Path | str):
        self._path = Path(path)
        self._file: IO[str] | None = None
        self._messages: list[Message] = []

    async def append_message(self, message: Message):
        self._messages.append(message)  # 先更新内存
        
        def _write():
            file = self._get_file()
            json.dump(message.model_dump(), file)
            file.write("\n")
        
        await asyncio.to_thread(_write)  # 后写入文件

    def _get_file(self) -> IO[str]:
        if self._file is None:
            self._file = open(self._path, "a", encoding="utf-8")
        return self._file
```

**问题**：
1. 这段代码存在什么问题？
2. 如果 `_write()` 抛出异常，会发生什么？
3. 如何修复这些问题？

### 19. 分析以下代码，说明 `__iadd__` 和 `__add__` 的区别和使用场景。（10 分）

```python
class SimpleToolset:
    _tool_dict: dict[str, ToolType]
    
    def __init__(self, tools: Iterable[ToolType] | None = None):
        self._tool_dict = {}
        if tools:
            for tool in tools:
                self += tool  # 使用 __iadd__
    
    def __iadd__(self, tool: ToolType) -> Self:
        self._tool_dict[tool.name] = tool
        return self
    
    def __add__(self, tool: ToolType) -> "SimpleToolset":
        new_toolset = SimpleToolset()
        new_toolset._tool_dict = self._tool_dict.copy()
        new_toolset += tool
        return new_toolset
```

**问题**：
1. `self += tool` 和 `self = self + tool` 有什么区别？
2. 在 `__init__` 中使用 `self += tool` 而不是 `self.add_tool(tool)` 有什么优势？
3. 如果只实现 `__add__` 而不实现 `__iadd__`，`self += tool` 会如何工作？

---

## 第四部分：应用题（每题 10 分，共 20 分）

### 20. 设计一个单例模式的类，使用 `__new__` 方法实现，并说明为什么使用 `__new__` 而不是 `__init__`。（10 分）

**要求**：
- 实现单例模式
- 使用 `__new__` 方法
- 说明设计理由
- 考虑线程安全（可选加分）

### 21. 设计一个自定义类型，实现 Pydantic 的 `__get_pydantic_core_schema__` 方法，用于验证和转换 URL 字符串。（10 分）

**要求**：
- 实现 `URL` 类
- 实现 `__get_pydantic_core_schema__` 方法
- 验证 URL 格式
- 自动添加 `https://` 前缀（如果缺失）
- 提供使用示例

---

## 第五部分：综合题（20 分）

### 22. 综合应用：设计一个简单的配置管理系统（20 分）

**需求**：
1. 使用 `__init_subclass__` 实现配置类的自动注册
2. 使用 `__get_pydantic_core_schema__` 实现配置验证
3. 使用 `asyncio.to_thread` 实现异步文件读写
4. 使用 `__enter__` 和 `__exit__` 实现上下文管理器
5. 使用 `__call__` 使配置对象可调用（返回配置值）

**要求**：
- 实现 `ConfigBase` 基类，使用 `__init_subclass__` 注册配置类
- 实现 `ConfigManager` 类，支持异步加载和保存配置
- 实现 `__get_pydantic_core_schema__` 验证配置格式
- 实现上下文管理器，确保资源正确释放
- 提供完整的使用示例

**评分标准**：
- 功能完整性（10 分）
- 代码质量（5 分）
- 设计合理性（5 分）

---

## 考试结束

请将答案写在答题纸上，注意字迹清晰，代码格式规范。

