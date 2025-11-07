# Python 高级特性与 Pydantic 应用考试答案

## 第一部分：选择题答案

### 1. B
**解析**：`__init_subclass__` 在子类定义时调用，而不是在实例化时调用。

### 2. B
**解析**：`asyncio.to_thread()` 的主要作用是在线程池中执行同步阻塞函数，避免阻塞事件循环，让其他异步任务可以继续执行。

### 3. B
**解析**：`__get_pydantic_core_schema__` 在模型类定义时调用，用于生成验证模式，而不是在实例化或验证时调用。

### 4. B
**解析**：`self += tool` 会调用 `__iadd__` 方法（就地加法操作符），而不是 `__add__`。

### 5. B
**解析**：在元类的 `__new__` 方法中，第一个参数 `cls` 代表元类本身，而不是被创建的类。

### 6. B
**解析**：`__new__` 先调用（创建实例），然后 `__init__` 后调用（初始化实例）。

### 7. B
**解析**：`__del__` 方法的主要作用是清理资源，在 `JsonlLinearStorage` 中用于关闭文件。

### 8. B
**解析**：`__annotations__` 存储的是类的类型注解信息，是一个字典。

### 9. B
**解析**：`__aiter__` 和 `__anext__` 用于异步迭代，不是同步迭代。

### 10. C
**解析**：`__get_pydantic_core_schema__` 的返回值类型是 `core_schema.CoreSchema`。

---

## 第二部分：简答题答案

### 11. `__init_subclass__` 和 `__init__` 的区别

**调用时机**：
- `__init_subclass__`：在子类定义时调用（Class Definition Time）
- `__init__`：在实例化时调用（Instance Creation Time）

**用途**：
- `__init_subclass__`：用于在子类定义时执行初始化逻辑，如验证子类、注册子类等
- `__init__`：用于初始化实例属性

**参数**：
- `__init_subclass__`：`(cls, **kwargs)` - cls 是子类
- `__init__`：`(self, *args, **kwargs)` - self 是实例

**示例**：
```python
class Base:
    def __init_subclass__(cls, **kwargs):
        print(f"子类 {cls.__name__} 被定义")
        super().__init_subclass__(**kwargs)

class Sub(Base):  # 这里会调用 __init_subclass__
    pass

obj = Sub()  # 这里会调用 __init__
```

### 12. `asyncio.to_thread()` 的工作原理

**工作原理**：
1. 将同步阻塞函数提交到线程池
2. 立即返回一个协程对象
3. `await` 等待线程池执行完成
4. 返回函数执行结果

**为什么在文件 I/O 中使用**：
- 文件 I/O 是阻塞操作，会阻塞事件循环
- 使用 `asyncio.to_thread()` 可以在后台线程执行，不阻塞事件循环
- 其他异步任务可以继续执行，提高并发性能

**示例**：
```python
async def append_message(self, message: Message):
    def _write():
        file = self._get_file()
        json.dump(message.model_dump(), file)  # 阻塞操作
        file.write("\n")
    
    await asyncio.to_thread(_write)  # 在后台线程执行，不阻塞事件循环
```

### 13. `__iadd__` 和 `__add__` 的区别

**区别**：
- `__iadd__`：就地加法操作符（`+=`），修改自身并返回自身
- `__add__`：普通加法操作符（`+`），创建新对象并返回

**在 `SimpleToolset` 中使用 `__iadd__` 的原因**：
1. **语法简洁**：`self += tool` 比 `self.add_tool(tool)` 更简洁
2. **支持链式操作**：可以继续使用 `+=` 添加工具
3. **符合 Python 习惯**：使用魔法方法实现运算符重载
4. **性能更好**：就地修改，不需要创建新对象

**示例**：
```python
# 使用 __iadd__
toolset = SimpleToolset()
toolset += tool1  # 修改自身
toolset += tool2  # 继续修改自身

# 使用 __add__
toolset = SimpleToolset()
toolset = toolset + tool1  # 创建新对象
toolset = toolset + tool2  # 再次创建新对象（效率低）
```

### 14. `__get_pydantic_core_schema__` 的作用和多态分发

**作用**：
1. 在模型类定义时生成验证模式
2. 自定义类型的验证逻辑
3. 注册验证函数到 Pydantic 的核心模式中

**多态分发实现**：
1. 在 `__get_pydantic_core_schema__` 中定义验证函数
2. 验证函数根据 `type` 字段从注册表中查找对应的子类
3. 调用子类的 `model_validate` 方法进行验证
4. 返回验证后的子类实例

**示例**：
```python
@classmethod
def __get_pydantic_core_schema__(cls, source_type, handler):
    def validate(value: Any) -> Any:
        if isinstance(value, dict) and "type" in value:
            target_class = cls.__content_part_registry[value["type"]]
            return target_class.model_validate(value)
        raise ValueError(f"Cannot validate {value} as ContentPart")
    return core_schema.no_info_plain_validator_function(validate)
```

### 15. 元类的 `__new__` 和实例的 `__new__` 的区别

**元类的 `__new__`**：
- **调用时机**：类定义时（Class Definition Time）
- **参数**：`(cls, name, bases, namespace, **kwargs)`
  - `cls`：元类本身
  - `name`：类名（字符串）
  - `bases`：基类元组
  - `namespace`：类的命名空间字典
- **返回值**：类对象
- **用途**：创建类对象，可以修改类定义

**实例的 `__new__`**：
- **调用时机**：实例化时（Instance Creation Time）
- **参数**：`(cls, *args, **kwargs)`
  - `cls`：类本身
  - `args`：位置参数
  - `kwargs`：关键字参数
- **返回值**：实例对象
- **用途**：创建实例对象，可以控制实例创建

**示例**：
```python
# 元类的 __new__
class MyMeta(type):
    def __new__(cls, name, bases, namespace, **kwargs):
        print(f"创建类: {name}")
        return super().__new__(cls, name, bases, namespace)

# 实例的 __new__
class MyClass:
    def __new__(cls, *args, **kwargs):
        print(f"创建实例: {cls.__name__}")
        return super().__new__(cls)
```

### 16. `JsonlLinearStorage.append_message` 的数据一致性问题

**问题**：
1. 先更新内存（`self._messages.append(message)`）
2. 后写入文件（`await asyncio.to_thread(_write)`）
3. 如果写入失败，内存和文件状态不一致

**修复方法**：
1. 先写入文件，成功后再更新内存
2. 添加异常处理
3. 使用 `file.flush()` 确保数据写入磁盘

**修复后的代码**：
```python
async def append_message(self, message: Message):
    def _write():
        try:
            file = self._get_file()
            json.dump(message.model_dump(), file)
            file.write("\n")
            file.flush()  # 确保数据写入磁盘
        except (OSError, TypeError) as e:
            raise OSError(f"Failed to write message: {e}") from e
    
    await asyncio.to_thread(_write)  # 先写入文件
    await super().append_message(message)  # 成功后再更新内存
```

---

## 第三部分：代码分析题答案

### 17. 代码执行流程分析

**1. 定义 `TextPart` 类时的调用顺序**：
```
1. Python 解释器解析类定义
   ↓
2. 元类的 __new__ 被调用（BaseModel 的元类）
   ↓
3. ContentPart.__init_subclass__ 被调用
   - 验证 type 字段
   - 注册到 __content_part_registry
   ↓
4. TextPart 类定义完成
```

**2. 定义 `Message` 类时的调用顺序**：
```
1. Python 解释器解析类定义
   ↓
2. 元类的 __new__ 被调用（BaseModel 的元类）
   ↓
3. 解析字段类型：list[ContentPart]
   ↓
4. ContentPart.__get_pydantic_core_schema__ 被调用
   - 生成验证函数 validate
   - 返回 core_schema
   ↓
5. 注册验证函数到 Message.content 字段
   ↓
6. Message 类定义完成
```

**3. 创建 `Message` 实例时的验证流程**：
```
1. Message.model_validate() 被调用
   ↓
2. 使用之前生成的 validate 函数验证 content 字段
   ↓
3. validate 函数检查 value 是否为 dict 且包含 "type"
   ↓
4. 从 __content_part_registry 中查找对应的子类
   ↓
5. 调用子类的 model_validate() 方法
   ↓
6. 返回验证后的子类实例
```

### 18. 代码问题分析

**1. 存在的问题**：
- **数据一致性问题**：先更新内存，后写入文件，如果写入失败，内存和文件状态不一致
- **缺少异常处理**：`_write()` 可能抛出异常，但没有处理
- **资源泄漏风险**：如果写入过程中抛出异常，文件可能未正确关闭

**2. 如果 `_write()` 抛出异常**：
- 内存中的 `_messages` 已经更新
- 文件可能未写入或部分写入
- 导致数据不一致

**3. 修复方法**：
```python
async def append_message(self, message: Message):
    def _write():
        try:
            file = self._get_file()
            json.dump(message.model_dump(), file)
            file.write("\n")
            file.flush()  # 确保数据写入磁盘
        except (OSError, TypeError) as e:
            raise OSError(f"Failed to write message: {e}") from e
    
    await asyncio.to_thread(_write)  # 先写入文件
    await super().append_message(message)  # 成功后再更新内存

def _get_file(self) -> IO[str]:
    if self._file is None:
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._file = open(self._path, "a", encoding="utf-8")
        except (PermissionError, OSError) as e:
            raise OSError(f"Failed to open file: {e}") from e
    return self._file
```

### 19. `__iadd__` 和 `__add__` 的区别分析

**1. `self += tool` 和 `self = self + tool` 的区别**：
- `self += tool`：调用 `__iadd__`，修改自身并返回自身
- `self = self + tool`：调用 `__add__`，创建新对象并返回

**2. 在 `__init__` 中使用 `self += tool` 的优势**：
- **语法简洁**：比 `self.add_tool(tool)` 更简洁
- **支持链式操作**：可以继续使用 `+=` 添加工具
- **符合 Python 习惯**：使用魔法方法实现运算符重载
- **性能更好**：就地修改，不需要创建新对象

**3. 如果只实现 `__add__` 而不实现 `__iadd__`**：
- `self += tool` 会回退到 `self = self + tool`
- 会调用 `__add__` 方法
- 创建新对象，效率较低

---

## 第四部分：应用题答案

### 20. 单例模式实现

```python
class Singleton:
    _instance = None
    
    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            print(f"创建新实例: {cls.__name__}")
            cls._instance = super().__new__(cls)
        else:
            print(f"返回已存在的实例: {cls.__name__}")
        return cls._instance
    
    def __init__(self, value=None):
        # 注意：每次调用 __init__ 都会执行，但实例是同一个
        if not hasattr(self, '_initialized'):
            self.value = value
            self._initialized = True

# 使用示例
s1 = Singleton('test1')
s2 = Singleton('test2')
print(s1 is s2)  # True
print(s1.value)  # 'test1'（第一次初始化的值）

# 线程安全版本（可选加分）
import threading

class ThreadSafeSingleton:
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
```

**为什么使用 `__new__` 而不是 `__init__`**：
- `__new__` 在 `__init__` 之前调用，可以控制实例创建
- `__init__` 每次实例化都会调用，无法控制实例的唯一性
- 单例模式需要在创建实例时检查是否已存在，这需要在 `__new__` 中完成

### 21. URL 类型实现

```python
from pydantic import BaseModel, GetCoreSchemaHandler
from pydantic_core import core_schema
from urllib.parse import urlparse

class URL:
    def __init__(self, url: str):
        self.url = url
    
    def __str__(self) -> str:
        return self.url
    
    def __repr__(self) -> str:
        return f"URL('{self.url}')"
    
    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler: GetCoreSchemaHandler):
        def validate_url(value: Any) -> URL:
            if isinstance(value, URL):
                return value
            
            if not isinstance(value, str):
                raise ValueError(f"URL must be a string, got {type(value)}")
            
            # 自动添加 https:// 前缀（如果缺失）
            if not value.startswith(('http://', 'https://')):
                value = f"https://{value}"
            
            # 验证 URL 格式
            parsed = urlparse(value)
            if not parsed.scheme or not parsed.netloc:
                raise ValueError(f"Invalid URL format: {value}")
            
            return cls(value)
        
        return core_schema.no_info_plain_validator_function(validate_url)

# 使用示例
class Config(BaseModel):
    website: URL
    api_endpoint: URL

# 测试
config = Config.model_validate({
    "website": "example.com",  # 自动添加 https://
    "api_endpoint": "https://api.example.com"
})

print(config.website)  # URL('https://example.com')
print(config.api_endpoint)  # URL('https://api.example.com')
```

---

## 第五部分：综合题答案

### 22. 配置管理系统实现

```python
import asyncio
import json
from abc import ABC
from pathlib import Path
from typing import Any, ClassVar
from pydantic import BaseModel, GetCoreSchemaHandler
from pydantic_core import core_schema

# 1. 配置基类，使用 __init_subclass__ 注册配置类
class ConfigBase(BaseModel, ABC):
    _registry: ClassVar[dict[str, type["ConfigBase"]]] = {}
    
    @classmethod
    def __init_subclass__(cls, config_type: str | None = None, **kwargs):
        super().__init_subclass__(**kwargs)
        if config_type:
            cls._registry[config_type] = cls
            cls._config_type = config_type
    
    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler: GetCoreSchemaHandler):
        if cls.__name__ == "ConfigBase":
            def validate_config(value: Any) -> Any:
                if isinstance(value, dict) and "type" in value:
                    config_type = value["type"]
                    if config_type not in cls._registry:
                        raise ValueError(f"Unknown config type: {config_type}")
                    target_class = cls._registry[config_type]
                    return target_class.model_validate(value)
                raise ValueError(f"Cannot validate {value} as ConfigBase")
            return core_schema.no_info_plain_validator_function(validate_config)
        return handler(source_type)

# 2. 具体配置类
class DatabaseConfig(ConfigBase, config_type="database"):
    host: str
    port: int
    database: str

class APIConfig(ConfigBase, config_type="api"):
    base_url: str
    timeout: int

# 3. 配置管理器，使用 asyncio.to_thread 和上下文管理器
class ConfigManager:
    def __init__(self, path: Path | str):
        self._path = Path(path)
        self._configs: dict[str, ConfigBase] = {}
        self._file = None
    
    async def load(self):
        """异步加载配置"""
        if not self._path.exists():
            return
        
        def _load():
            with open(self._path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data
        
        data = await asyncio.to_thread(_load)
        
        for key, value in data.items():
            config = ConfigBase.model_validate(value)
            self._configs[key] = config
    
    async def save(self):
        """异步保存配置"""
        def _save():
            data = {
                key: {
                    "type": config._config_type,
                    **config.model_dump()
                }
                for key, config in self._configs.items()
            }
            with open(self._path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        
        await asyncio.to_thread(_save)
    
    def __enter__(self):
        """进入上下文管理器"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """退出上下文管理器"""
        if self._file:
            self._file.close()
        return False
    
    def __call__(self, key: str) -> ConfigBase:
        """使配置管理器可调用"""
        if key not in self._configs:
            raise KeyError(f"Config '{key}' not found")
        return self._configs[key]
    
    def set_config(self, key: str, config: ConfigBase):
        """设置配置"""
        self._configs[key] = config

# 4. 使用示例
async def main():
    # 使用上下文管理器
    async with ConfigManager("config.json") as manager:
        # 加载配置
        await manager.load()
        
        # 设置配置
        manager.set_config("db", DatabaseConfig(
            host="localhost",
            port=5432,
            database="mydb"
        ))
        
        manager.set_config("api", APIConfig(
            base_url="https://api.example.com",
            timeout=30
        ))
        
        # 保存配置
        await manager.save()
        
        # 使用 __call__ 获取配置
        db_config = manager("db")
        print(f"Database: {db_config.host}:{db_config.port}/{db_config.database}")
        
        api_config = manager("api")
        print(f"API: {api_config.base_url} (timeout: {api_config.timeout}s)")

if __name__ == "__main__":
    asyncio.run(main())
```

**设计说明**：
1. **`__init_subclass__`**：自动注册配置类到注册表
2. **`__get_pydantic_core_schema__`**：实现多态分发，根据 `type` 字段选择配置类
3. **`asyncio.to_thread`**：异步文件读写，不阻塞事件循环
4. **`__enter__` 和 `__exit__`**：上下文管理器，确保资源正确释放
5. **`__call__`**：使配置管理器可调用，提供简洁的 API

**评分要点**：
- 功能完整性：所有要求的功能都已实现（10 分）
- 代码质量：代码清晰、规范、有注释（5 分）
- 设计合理性：设计合理，符合 Python 最佳实践（5 分）

---

## 考试结束

**总分计算**：
- 选择题：10 题 × 2 分 = 20 分
- 简答题：6 题 × 5 分 = 30 分
- 代码分析题：3 题 × 10 分 = 30 分
- 应用题：2 题 × 10 分 = 20 分
- **总分：100 分**

**评分标准**：
- 90-100 分：优秀
- 80-89 分：良好
- 70-79 分：中等
- 60-69 分：及格
- 60 分以下：不及格

