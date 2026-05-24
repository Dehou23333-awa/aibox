# AIBOX (AI Skill Adapter for Python)

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

**一句话描述**：一个帮助现有 Python 项目快速导出为 Claude/AI Skill 格式的开发工具，让 AI 能够通过命令行调用你项目中的现有函数。

**核心理念**：开发者只需添加一行 `@export_skill` 装饰器，即可让任何 Python 函数变成 AI 可调用的能力，无缝集成到 Claude Desktop 等 AI 代理中。

## 🌟 特性
- **极简接入**：只需一行装饰器 `@export_skill`，不影响原有业务逻辑。
- **自动解析**：自动解析函数签名、类型注解以及 Docstring（支持 Google 和 Sphinx 风格），生成完善的 AI 提示信息。
- **静态扫描**：通过 AST 语法树静态扫描项目中的工具函数，安全无副作用。
- **一键导出**：自动生成符合规范的 `SKILL.md` 和独立的 CLI 调用脚本。
- **权限控制**：支持标记敏感操作（`requires_approval=True`），提示用户进行授权。

---

## 🚀 快速上手

### 1. 安装 AIBOX

你可以通过源码在本地环境中进行安装：

```bash
git clone https://github.com/your-username/aibox.git
cd aibox
pip install -e .
```

### 2. 标记你的函数 (使用装饰器)

在你的 Python 项目中，引入 `aibox` 并使用 `@export_skill` 装饰你想要暴露给 AI 的函数。

```python
# your_project/weather.py
import aibox

@aibox.export_skill(name="fetch_weather", description="获取指定城市的天气信息")
def fetch_weather(city: str, days: int = 1) -> dict:
    """
    Args:
        city (str): 想要查询的城市名称
        days (int): 预测未来几天（默认 1 天）
    """
    # 你的业务逻辑
    return {"city": city, "temperature": 25, "condition": "Sunny"}

@aibox.export_skill(requires_approval=True, description="删除系统文件")
def delete_file(filepath: str) -> str:
    """
    :param filepath: 要删除的文件路径
    """
    import os
    os.remove(filepath)
    return f"File {filepath} deleted."
```

### 3. 扫描与测试（可选）

开发阶段可以扫描项目或直接动态测试函数是否能被正常调用：

```bash
# 扫描目录下的所有导出工具
aibox scan ./your_project

# 动态测试单个函数
aibox test fetch_weather --params '{"city": "Beijing", "days": 3}' --project-root ./your_project
```

### 4. 导出为 Claude Skill

通过 CLI 一键生成供 AI 使用的 Skill 文件夹：

```bash
aibox export-skill ./your_project --output my_claude_skill
```

生成的 `my_claude_skill` 目录结构如下：
```text
my_claude_skill/
├── SKILL.md                  # 包含详细的工具说明与参数定义，供 AI 阅读
└── scripts/
    ├── executor.py           # 公共执行运行时
    ├── fetch_weather.py      # 每个函数生成的独立执行脚本
    └── delete_file.py
```

### 5. 安装到 Claude / 你的 AI 代理中

以 Claude Desktop 为例（或全局的 AI Skill 存储库）：
将生成的 `my_claude_skill` 文件夹拷贝到你的 AI 设定的 Skills 路径下，重启客户端后，AI 就可以直接理解并调用 `scripts/fetch_weather.py` 来获取真实数据了！

---

## 🛠 工作原理

1. **AST 扫描**：`aibox scan` 采用 Python 抽象语法树（AST），无需导入代码即可找到所有的 `@export_skill` 节点，提取出参数名与默认值。
2. **Docstring 解析**：正则解析 Google / Sphinx 格式的注释，自动提取参数对应的中文/英文描述。
3. **独立脚本生成**：针对每个函数生成一个独立的入口 Python 脚本。
4. **动态执行**：生成的脚本在运行时，会通过 `aibox.cli_executor` 动态将你的主项目路径加入 `sys.path`，加载目标模块并将传入的 JSON 字符串映射为 `**kwargs` 参数执行函数。

## 📝 证书
MIT License.
