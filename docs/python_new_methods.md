# Python 中不同类型的 __new__ 方法详解

## 概述

`__new__` 是 Python 中用于创建对象的方法，它在 `__init__` 之前被调用。不同类型的 `__new__` 方法有不同的用途和调用时机。

## 1. 元类的 __new__（类的 __new__）

### 定义
元类的 `__new__` 用于创建类对象本身，而不是类的实例。

### 调用时机
- **时机**：类定义时（Class Definition Time）
- **不调用时机**：实例化时

### 签名
```python
def __new__(cls, name, bases, namespace, **kwargs):
    # cls: 元类本身
    # name: 类名（字符串）
    # bases: 基类元组
    # namespace: 类的命名空间字典
    # kwargs: 额外的关键字参数
    return super().__new__(cls, name, bases, namespace)
```

### 示例
```python
class MyMeta(type):
    def __new__(cls, name, bases, namespace, **kwargs):
        print(f"创建类: {name}")
        print(f"基类: {bases}")
        print(f"命名空间: {list(namespace.keys())}")
        return super().__new__(cls, name, bases, namespace)

class MyClass(metaclass=MyMeta):
    attr = 'value'
    def method(self):
        pass
# 输出: 创建类: MyClass
```

### 应用场景
- **Pydantic BaseModel**: 拦截类定义，解析类型注解
- **ORM 框架**: 自动生成数据库映射
- **装饰器模式**: 修改类定义

### 在你的代码中
Pydantic 的 `BaseModel` 使用元类机制拦截类定义：
```python
class Message(BaseModel):  # BaseModel 使用元类
    content: list[ContentPart]  # 在类定义时解析类型
```

## 2. 实例的 __new__（对象的 __new__）

### 定义
实例的 `__new__` 用于创建类的实例对象。

### 调用时机
- **时机**：实例化时（Instance Creation Time）
- **调用顺序**：在 `__init__` 之前

### 签名
```python
def __new__(cls, *args, **kwargs):
    # cls: 类本身
    # args: 位置参数
    # kwargs: 关键字参数
    instance = super().__new__(cls)
    return instance
```

### 示例
```python
class MyClass:
    def __new__(cls, *args, **kwargs):
        print(f"创建实例: {cls.__name__}")
        instance = super().__new__(cls)
        return instance
    
    def __init__(self, value):
        print(f"初始化实例: {value}")
        self.value = value

obj = MyClass('test')
# 输出:
# 创建实例: MyClass
# 初始化实例: test
```

### 调用顺序
```
1. __new__ 被调用（创建实例）
   ↓
2. __init__ 被调用（初始化实例）
```

### 应用场景
- 控制实例创建过程
- 实现单例模式
- 实现工厂模式
- 实现不可变类型

## 3. 单例模式的 __new__

### 定义
通过 `__new__` 确保类只有一个实例。

### 实现
```python
class Singleton:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

s1 = Singleton()
s2 = Singleton()
assert s1 is s2  # True
```

### 特点
- 第一次调用创建实例
- 后续调用返回同一个实例
- 线程不安全（需要加锁）

### 应用场景
- 配置管理
- 日志记录器
- 数据库连接池

## 4. 不可变类型的 __new__

### 定义
通过 `__new__` 创建不可变对象，属性在创建后不能修改。

### 实现
```python
class ImmutablePoint:
    def __new__(cls, x, y):
        instance = super().__new__(cls)
        # 使用 object.__setattr__ 绕过 __setattr__
        object.__setattr__(instance, 'x', x)
        object.__setattr__(instance, 'y', y)
        return instance
    
    def __setattr__(self, name, value):
        raise AttributeError(f"'{self.__class__.__name__}' object is immutable")

p = ImmutablePoint(1, 2)
# p.x = 3  # 会抛出 AttributeError
```

### 特点
- 属性在 `__new__` 中设置
- 重写 `__setattr__` 阻止修改
- 类似 `tuple`、`frozenset` 等内置不可变类型

### 应用场景
- 配置对象
- 常量对象
- 值对象（Value Object）

## 5. 工厂模式的 __new__

### 定义
通过 `__new__` 根据参数返回不同的子类实例。

### 实现
```python
class Shape:
    def __new__(cls, shape_type, *args, **kwargs):
        if shape_type == 'circle':
            return Circle(*args, **kwargs)
        elif shape_type == 'rectangle':
            return Rectangle(*args, **kwargs)
        else:
            raise ValueError(f'Unknown shape type: {shape_type}')

class Circle(Shape):
    def __init__(self, radius):
        self.radius = radius

class Rectangle(Shape):
    def __init__(self, width, height):
        self.width = width
        self.height = height

circle = Shape('circle', 5)  # 返回 Circle 实例
```

### 特点
- 根据参数返回不同的子类
- 隐藏具体的实现类
- 提供统一的接口

### 应用场景
- 多态创建
- 插件系统
- 策略模式

## 6. 缓存模式的 __new__

### 定义
通过 `__new__` 缓存实例，相同参数返回同一个实例。

### 实现
```python
class Cached:
    _cache = {}
    
    def __new__(cls, key, value):
        if key in cls._cache:
            return cls._cache[key]
        instance = super().__new__(cls)
        instance.key = key
        instance.value = value
        cls._cache[key] = instance
        return instance

c1 = Cached('key1', 'value1')
c2 = Cached('key1', 'value2')  # 返回缓存的实例
assert c1 is c2  # True
```

### 特点
- 相同参数返回同一个实例
- 节省内存
- 需要管理缓存大小

### 应用场景
- 字符串缓存（Python 的字符串驻留）
- 对象池
- 资源管理

## 7. 其他相关方法

### 7.1 __init__

**调用时机**：实例化时，在 `__new__` 之后

**作用**：初始化实例属性

**签名**：
```python
def __init__(self, *args, **kwargs):
    # self: 实例对象
    # 初始化实例属性
    pass
```

### 7.2 __init_subclass__

**调用时机**：子类定义时（Class Definition Time）

**作用**：在子类定义时执行初始化逻辑

**签名**：
```python
def __init_subclass__(cls, **kwargs):
    # cls: 子类
    # kwargs: 额外的关键字参数
    super().__init_subclass__(**kwargs)
```

### 7.3 __get_pydantic_core_schema__

**调用时机**：模型类定义时（Model Class Definition Time）

**作用**：生成 Pydantic 验证模式

**签名**：
```python
@classmethod
def __get_pydantic_core_schema__(cls, source_type, handler):
    # cls: 类本身
    # source_type: 源类型
    # handler: 模式处理器
    return core_schema
```

## 8. 调用时机对比

| 方法 | 调用时机 | 调用频率 | 参数 |
|------|---------|---------|------|
| 元类的 `__new__` | 类定义时 | 每个类一次 | `(cls, name, bases, namespace)` |
| 实例的 `__new__` | 实例化时 | 每次实例化 | `(cls, *args, **kwargs)` |
| `__init__` | 实例化时 | 每次实例化 | `(self, *args, **kwargs)` |
| `__init_subclass__` | 子类定义时 | 每个子类一次 | `(cls, **kwargs)` |
| `__get_pydantic_core_schema__` | 模型类定义时 | 每个使用该类型的模型一次 | `(cls, source_type, handler)` |

## 9. 调用顺序

### 类定义时的顺序
```
1. Python 解释器解析类定义
   ↓
2. 元类的 __new__ 被调用（如果有）
   ↓
3. 元类的 __init__ 被调用（如果有）
   ↓
4. __init_subclass__ 被调用（如果有）
   ↓
5. __get_pydantic_core_schema__ 被调用（如果有）
   ↓
6. 类定义完成
```

### 实例化时的顺序
```
1. 调用类的 __new__ 方法
   ↓
2. __new__ 返回实例
   ↓
3. 调用 __init__ 方法
   ↓
4. 实例创建完成
```

## 10. 总结

### 关键区别

1. **元类的 `__new__`**：
   - 用于创建类对象
   - 在类定义时调用
   - 可以修改类定义

2. **实例的 `__new__`**：
   - 用于创建实例对象
   - 在实例化时调用
   - 可以控制实例创建

3. **`__init__`**：
   - 用于初始化实例
   - 在 `__new__` 之后调用
   - 不能返回实例

4. **`__init_subclass__`**：
   - 用于子类初始化
   - 在子类定义时调用
   - 可以验证和配置子类

5. **`__get_pydantic_core_schema__`**：
   - 用于生成验证模式
   - 在模型类定义时调用
   - 可以自定义验证逻辑

### 使用建议

- **元类的 `__new__`**：用于框架和库，拦截类定义
- **实例的 `__new__`**：用于控制实例创建，实现特殊模式
- **`__init__`**：用于初始化实例属性（最常用）
- **`__init_subclass__`**：用于验证和配置子类
- **`__get_pydantic_core_schema__`**：用于 Pydantic 自定义类型验证

