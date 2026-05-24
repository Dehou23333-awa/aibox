# AI Skill Adapter 设计方案 (for Claude Code)

## 项目定位

**一句话描述**：一个帮助现有Python项目快速导出为Claude Skill格式的开发工具，让AI能够通过命令行调用项目中的函数。

**核心理念**：开发者只需添加一行 `@export_skill` 装饰器，即可让任何Python函数变成AI可调用的能力。

## 项目结构

```
aibox/                          # 根目录
├── aibox/                      # 运行时库
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── decorator.py        # @export_skill 装饰器
│   │   ├── registry.py         # 全局注册表（内存存储）
│   │   └── models.py           # Tool, Parameter 等 Pydantic 模型
│   └── cli_executor.py         # 公共执行逻辑（被生成的脚本调用）
├── aibox_cli/                  # 命令行工具（独立包）
│   ├── __init__.py
│   ├── main.py                 # click 入口
│   ├── commands/
│   │   ├── scan.py             # 扫描装饰器
│   │   ├── export_skill.py     # 导出 Skill
│   │   ├── test.py             # 测试调用
│   │   └── run.py              # 执行单个工具（供生成脚本内部使用）
│   └── utils/
│       ├── ast_scanner.py      # AST 扫描（不执行代码）
│       ├── skill_generator.py  # 生成 SKILL.md 和 scripts/
│       └── import_helper.py    # 动态导入用户模块
├── examples/
│   └── demo.py                 # 示例项目
├── tests/
└── pyproject.toml
```

## 1. 运行时库（`aibox`）设计

### 1.1 装饰器 (`decorator.py`)

```python
def export_skill(
    name: Optional[str] = None,
    description: Optional[str] = None,
    requires_approval: bool = False,
):
    """
    装饰器：将函数标记为可导出的 Skill。
    自动从函数签名和 docstring 提取参数信息。
    """
```

**核心逻辑**：
- 使用 `inspect.signature` 获取参数列表及类型注解。
- 从 docstring 中解析参数描述（支持 Google/NumPy 风格，或简单按行）。
- 将函数信息存入全局 `ToolRegistry`。
- 原函数保持不变，不影响业务逻辑。

### 1.2 注册表 (`registry.py`)

```python
class ToolRegistry:
    _tools: Dict[str, Tool] = {}
    
    def register(self, tool: Tool)
    def get(self, name: str) -> Tool
    def list(self) -> List[Tool]
    def clear(self)
```

### 1.3 数据模型 (`models.py`)

```python
class Parameter(BaseModel):
    name: str
    type: str          # 映射为 JSON Schema 类型
    description: str
    required: bool
    default: Any = None

class Tool(BaseModel):
    name: str
    description: str
    parameters: List[Parameter]
    func: Callable
    requires_approval: bool = False
```

### 1.4 公共执行器 (`cli_executor.py`)

```python
def run_tool(tool_name: str, params_json: str, project_root: str = None) -> str:
    """
    被生成的脚本调用。
    动态导入用户项目（基于项目根目录），根据 tool_name 查找注册表中的函数，
    解析 params_json 为参数，调用函数，返回字符串结果。
    异常处理：捕获异常并返回错误信息（供 AI 读取）。
    """
```

**注意**：此模块会被 CLI 工具复制到生成的 Skill 包中，也可能作为独立包安装。

## 2. 命令行工具（`aibox_cli`）设计

### 2.1 主命令 `aibox`

```bash
aibox scan [PATH]              # 扫描目录，列出所有 @export_skill 函数
aibox export-skill [PATH] --output DIR   # 生成 Skill 文件夹
aibox test TOOL_NAME --params JSON       # 测试调用工具（动态执行）
aibox run TOOL_NAME --params JSON        # 内部命令，由生成的脚本调用
```

### 2.2 AST 扫描器 (`ast_scanner.py`)

**功能**：在不导入模块的情况下，找出所有被 `@export_skill` 装饰的函数。

**实现要点**：
- 递归遍历目录下所有 `.py` 文件（排除 `test_*`、`__pycache__`）。
- 使用 `ast.parse` 生成语法树。
- 识别装饰器：支持 `@export_skill`、`@aibox.export_skill`、`@ab.export_skill` 等常见别名。
- 提取函数名、参数名、docstring、行号等基本信息。

**注意**：扫描阶段不生成完整的 JSON Schema，只收集足够用于 `export-skill` 的信息。实际的参数类型映射可以在 `export-skill` 时通过静态分析或动态导入完成（推荐动态导入以获得更准确的类型）。

### 2.3 Skill 生成器 (`skill_generator.py`)

**输入**：扫描结果（函数列表）+ 项目根目录。  
**输出**：一个符合 Anthropic Skill 规范的文件夹。

**文件夹结构**：
```
skill_output/
├── SKILL.md
└── scripts/
    ├── executor.py            # 公共执行模块（复制自 aibox_cli.utils.executor）
    ├── tool1.py               # 每个工具一个脚本
    ├── tool2.py
    └── ...
```

**每个 `tool.py` 脚本内容**（模板）：
```python
#!/usr/bin/env python3
import sys
import json
import os
# 将项目根目录加入 sys.path，以便导入用户模块
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from executor import run_tool

if __name__ == "__main__":
    params = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    result = run_tool("TOOL_NAME", params, project_root=os.path.dirname(os.path.dirname(__file__)))
    print(result)
```

**`SKILL.md` 内容**：
```markdown
---
name: "{项目名} Skills"
description: "提供以下能力：{工具列表摘要}"
---

# 使用说明

你可以通过运行以下 Python 脚本来调用本 Skills 提供的功能。

## 可用工具

1. **tool1** - {描述}
   运行方式：
   ```bash
   python scripts/tool1.py '{"param1": "value1", "param2": 123}'
   ```

2. **tool2** - {描述}
   ...
```

**关键设计**：
- 生成的脚本使用 **绝对路径** 或基于脚本位置动态计算项目根目录，避免路径问题。
- 公共执行逻辑放在 `executor.py` 中，避免重复代码。
- `SKILL.md` 必须包含 YAML frontmatter 和清晰的命令示例，便于 Claude 理解和调用。

### 2.4 动态调用 (`run.py` / `test.py`)

**`test` 命令**：用于开发阶段快速验证。
- 动态导入用户模块（使用 `importlib`）。
- 从注册表中获取函数并调用。
- 打印参数和返回值。

**`run` 命令**：被生成的 `tool.py` 内部调用，与 `test` 逻辑类似，但输出格式更简洁（纯字符串，不含调试信息）。

### 2.5 依赖项

**CLI 工具依赖**（`aibox_cli`）：
- `click`：命令行界面
- `pydantic`：数据模型
- 无其他重量级依赖

**运行时库依赖**（`aibox`）：
- 无（或仅 `pydantic` 用于模型定义，但可考虑用 dataclasses 替代以降低依赖）。

**Skill 运行时依赖**：
- 用户项目本身可能依赖第三方库。生成的 Skill 脚本假设目标环境已安装这些依赖。执行 `run_tool` 时会直接导入用户模块，因此环境必须满足依赖。

## 3. 工作流示例

### 3.1 开发者使用

```python
# my_project/data_tools.py
import aibox

@aibox.export_skill(name="fetch_sales", description="获取某月的销售数据")
def fetch_sales(year: int, month: int) -> list:
    """返回销售记录列表"""
    # 原有逻辑
    return [...]
```

### 3.2 生成 Skill

```bash
cd my_project
aibox export-skill . --output ./claude_skill
```

得到 `claude_skill/` 文件夹。

### 3.3 安装到 Claude Desktop

将 `claude_skill` 文件夹复制到 `~/.claude/skills/`（或 Claude Desktop 指定的目录）。重启 Claude。

### 3.4 AI 调用

用户在 Claude 中输入：“帮我查一下今年1月的销售数据”。  
Claude 识别意图，构造命令并执行：
```bash
python ~/.claude/skills/claude_skill/scripts/fetch_sales.py '{"year":2026, "month":1}'
```
脚本输出 JSON 结果，Claude 解析并回复用户。

## 4. 关键技术决策

### 4.1 为什么不使用 MCP Server？
- **降低门槛**：Skill 格式对普通开发者更友好，无需理解 JSON-RPC 和异步 IO。
- **无进程开销**：AI 每次调用启动独立子进程，适合低频、无状态的函数。
- **生态兼容**：Anthropic 官方推动，Claude Desktop、Codex 等工具原生支持。
- **未来可扩展**：若需 MCP，可后续提供 `@expose_mcp` 装饰器共享注册表。

### 4.2 为什么每个 Skill 生成独立脚本？
- **AI 易理解**：命令直接对应工具名，无需子命令解析。
- **便于调试**：用户可单独运行脚本测试。
- **隔离性**：每个工具的脚本相互独立，修改一个不影响其他。

### 4.3 如何处理动态导入和依赖？
- 生成的 `executor.py` 将用户项目根目录添加到 `sys.path`。
- 动态导入用户模块时，使用 `importlib.import_module`。
- 如果用户模块本身有依赖（如 pandas、requests），需要目标环境中已安装。Skill 包不负责分发依赖，假设由用户自行管理（如通过 `requirements.txt`）。

### 4.4 参数 JSON Schema 生成策略
为了生成准确的参数类型映射（用于 `SKILL.md`），有两个方案：
1. **静态分析**（AST + 类型注解）：解析函数定义，提取注解类型（`int`、`str`、`list` 等）。优点是无需执行代码；缺点是无法处理复杂类型（如 `List[int]`）。
2. **动态导入**：在 `export-skill` 时临时导入模块，通过 `inspect` 获取运行时签名。优点是完全准确；缺点是需要用户代码可导入（可能触发副作用，如连接数据库）。

**推荐**：默认使用静态分析 + 类型注解映射（如 `int` -> `integer`）。如果用户希望更精确的描述，可以在装饰器中显式提供 `parameters` 参数（字典形式）。这样平衡准确性和安全性。

### 4.5 安全性考虑
- 生成的脚本在执行 `run_tool` 时，应**不进行任何沙箱**，因为 Skill 运行在用户本地，信任项目本身。
- 但需要提供 `requires_approval` 标志：当装饰器设置该标志时，生成的 `SKILL.md` 应提示 AI 需要用户确认（Anthropic Skill 支持 `interaction: required` 吗？目前规范未明确，但可以在描述中写“此操作需要用户批准”）。
- 参数校验：`run_tool` 应根据 JSON Schema 校验输入参数，拒绝非法参数。

## 5. 开发优先级（MVP）

1. **Week 1**：实现核心库 `aibox`
   - `@export_skill` 装饰器 + 注册表
   - 基础模型（Tool, Parameter）
   - 单元测试

2. **Week 2**：实现 CLI 工具 `aibox_cli`
   - `scan` 命令（AST 扫描）
   - `export-skill` 命令（生成 SKILL.md + 独立脚本 + executor.py）
   - `test` 命令（动态调用）

3. **Week 3**：完善与文档
   - 解析 docstring 中的参数描述
   - 支持 `requires_approval` 提示
   - 编写示例项目（如天气查询、文件处理）
   - README 和快速开始指南

4. **Week 4**：发布到 PyPI
   - `aibox` 和 `aibox-cli` 分别打包
   - 编写使用教程（视频/文字）

## 6. 未来扩展

- **支持更多语言**（C++/JS）：通过 AST 解析+脚本模板，生成对应语言的 Skill 脚本。
- **支持 MCP 导出**：复用装饰器信息，生成 MCP Server 代码。
- **支持远程 Skill**：将 Skill 打包成 Docker 镜像，通过 HTTP 调用。

## 7. 结论

本方案以 **Skill 导出为核心**，通过极简的装饰器 + CLI 工具，让任何 Python 函数变成 AI 可调用的能力。设计上强调 **零依赖、低侵入、易调试**，符合现有 AI 工具的 Skill 生态，可为开发者提供平滑的 AI 能力接入体验。

--- 

**备注**：此方案已考虑代码实现细节，可直接用于 Claude Code 的开发任务分配。如有任何疑问或需要调整，请随时告知。