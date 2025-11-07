def optimization_levels():
    """展示不同优化级别对编译的影响"""
    
    source = """
def example():
    x = 1
    y = 2
    return x + y
"""
    
    # 不同优化级别编译
    for optimize in [0, 1, 2]:
        code = compile(source, '<string>', 'exec', optimize=optimize)
        print(f"\n=== 优化级别 {optimize} ===")
        dis.dis(code)

optimization_levels()