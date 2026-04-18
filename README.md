# kuzu-kg-visualization-demo

## 一、项目介绍
`kuzu-kg-visualization-demo` 是一个基于知识图谱（Knowledge Graph）的组织架构可视化演示项目。该项目利用 **Kuzu**（一个快速、内嵌的图数据库）来存储和查询组织结构数据，并结合 **Streamlit** 和 **neo4j-viz** 在 Web 端提供交互式的图谱可视化展示。它能够直观地展示各节点层级关系，并支持对包含丰富属性的节点进行高亮展示。



## 二、项目结构

```text
kuzu-kg-visualization-demo/
├── app.py                     # Streamlit 主应用程序，负责查询图数据库并进行可视化渲染
├── scripts/
│   └── init_org_db.py         # 数据库初始化脚本，负责解析文本数据并入库
├── data/
│   ├── data/
│   │   └── 组织架构.txt       # 原始的组织架构树状结构文本数据
│   └── db/
│       └── kuzu_db.kuzu       # Kuzu 图数据库本地持久化存储目录
├── pyproject.toml             # 项目配置文件及依赖声明（支持 uv/pip）
├── uv.lock                    # uv 依赖锁定文件
└── README.md                  # 项目说明文档
```



## 三、运行方法

### 1、环境要求
- Python >= 3.12
- 推荐使用 [uv](https://github.com/astral-sh/uv) 进行依赖管理



### 2、安装与运行步骤

#### （1）**安装依赖**

如果你使用的是 `uv`：

```bash
uv sync
```
或者使用 `pip`（根据 `pyproject.toml` 中的 `dependencies` 安装）：
```bash
pip install kuzu neo4j-viz pandas streamlit
```



#### （2）**初始化图数据库**

在启动应用之前，需要先将原始文本数据解析并写入 Kuzu 数据库中：

```bash
python scripts/init_org_db.py
```
*运行成功后，会在 `data/db/` 目录下生成 `kuzu_db.kuzu` 数据库文件。*



#### （3）**启动可视化应用**

使用 Streamlit 运行主程序：

```bash
streamlit run app.py
```
*应用启动后，将在浏览器中自动打开（通常是 `http://localhost:8501`），你可以查看交互式的组织架构图谱及原始数据表。*



## 四、项目原理或实现方法

本项目的实现主要分为“数据解析与入库”和“查询与可视化”两个核心阶段：

1. **数据解析与入库 (`scripts/init_org_db.py`)**
   - **文本解析**：读取纯文本文件（`组织架构.txt`），通过分析每一行的缩进和特定符号（如 `├`, `└`, `│`, `─`）来计算层级关系（Level），从而提取出树状结构的节点（Node）和父子边（Edge）。
   - **属性生成**：为了演示属性图的特性，脚本会随机选取部分节点，为它们附加额外的属性（如名称、层级、ID等）。
   - **数据持久化**：使用 Kuzu 图数据库创建 Schema（包含节点表 `Entity` 和关系表 `HAS_CHILD`），并通过 Cypher 查询语言将所有节点和关系插入到本地数据库中。

2. **查询与可视化 (`app.py`)**
   - **数据查询**：Streamlit 应用连接到本地的 Kuzu 数据库，通过执行 Cypher 查询语句（例如 `MATCH (e:Entity) RETURN ...` 和 `MATCH (a)-[r:HAS_CHILD]->(b) RETURN ...`）获取所有实体和关系数据，并将其转化为 Pandas DataFrame。
   - **图谱渲染**：遍历查询结果，为不同层级的节点分配不同的颜色。针对带有附加属性的节点，添加 `★` 标记并放大显示。然后将这些数据封装为 `neo4j-viz` 的 `Node` 和 `Relationship` 对象，最终通过 `VisualizationGraph` 生成 HTML 并利用 Streamlit 的组件嵌入到网页中。



## 五、效果展示

![image-20260418101243455](./data/imgs/image-20260418101243455.png)

![image-20260418101309829](./data/imgs/image-20260418101309829.png)

![image-20260418101358352](./data/imgs/image-20260418101358352.png)

## 六、参考资料

- **Kuzu**: 快速且易用的内嵌图数据库。官方文档：[https://kuzudb.com/](https://kuzudb.com/)
- **Streamlit**: 纯 Python 快速构建数据 Web 应用的框架。官方文档：[https://streamlit.io/](https://streamlit.io/)
- **neo4j-viz**: 用于在 Python 环境中渲染交互式 Neo4j 图谱的轻量级可视化库。官方文档：[https://neo4j.com/docs/python-graph-visualization/current/](https://neo4j.com/docs/python-graph-visualization/current/)，中文版文档：[https://neo4j.ac.cn/docs/nvl-python/preview/index.html](https://neo4j.ac.cn/docs/nvl-python/preview/index.html)。
- **uv**: 极速的 Python 包和项目管理器。官方文档：[https://github.com/astral-sh/uv](https://github.com/astral-sh/uv)
- **`neo4j-viz`仓库**: https://github.com/neo4j/python-graph-visualization