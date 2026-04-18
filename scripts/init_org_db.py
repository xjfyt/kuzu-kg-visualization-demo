import os
import kuzu
import shutil
import random

DB_PATH = "../data/db/kuzu_db.kuzu"
TXT_PATH = "../data/data/组织架构.txt"


def parse_tree(text):
    lines = text.strip().split("\n")
    nodes = []
    edges = []
    stack = []

    node_id_counter = 1
    for line in lines:
        if not line.strip() or line.strip() == "│":
            continue

        name_start = 0
        for i, c in enumerate(line):
            if c not in ["├", "└", "│", "─", " "]:
                name_start = i
                break
        name = line[name_start:].strip()
        if not name or name == "无":
            continue

        level = name_start // 4
        node_id = f"n_{node_id_counter}"
        node_id_counter += 1

        node = {
            "id": node_id,
            "name": name,
            "level": level,
            "attr_age": "",
            "attr_location": "",
            "attr_status": "",
            "attr_email": "",
            "attr_phone": "",
        }
        nodes.append(node)

        while stack and stack[-1][0] >= level:
            stack.pop()

        if stack:
            parent_id = stack[-1][1]
            edges.append((parent_id, node_id))

        stack.append((level, node_id))

    return nodes, edges


def init_db():
    print("正在从文件读取文本...")
    with open(TXT_PATH, "r", encoding="utf-8") as f:
        text = f.read()

    print("正在解析文本...")
    nodes, edges = parse_tree(text)

    print(f"成功提取 {len(nodes)} 个节点和 {len(edges)} 条边。")

    # Pick 10 random nodes to add 5 attributes
    random.seed(42)  # For reproducibility
    random_nodes = random.sample(nodes, min(10, len(nodes)))
    for i, node in enumerate(random_nodes):
        node["attr_age"] = str(random.randint(22, 50))
        node["attr_location"] = random.choice(
            ["Hefei", "Beijing", "Shanghai", "Shenzhen"]
        )
        node["attr_status"] = random.choice(["Active", "On Leave", "Probation"])
        node["attr_email"] = f"user_{node['id']}@company.com"
        node["attr_phone"] = f"13800138{str(i).zfill(3)}"

    print("正在初始化 Kuzu 数据库...")
    if os.path.exists(DB_PATH):
        if os.path.isdir(DB_PATH):
            shutil.rmtree(DB_PATH)
        else:
            os.remove(DB_PATH)

    # Ensure data directory exists
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    db = kuzu.Database(DB_PATH)
    conn = kuzu.Connection(db)

    print("正在创建 Schema...")
    conn.execute(
        "CREATE NODE TABLE Entity (id STRING, name STRING, level INT64, attr_age STRING, attr_location STRING, attr_status STRING, attr_email STRING, attr_phone STRING, PRIMARY KEY (id))"
    )
    conn.execute("CREATE REL TABLE HAS_CHILD (FROM Entity TO Entity)")

    print("正在插入数据...")
    # Insert Nodes
    for n in nodes:
        query = "CREATE (e:Entity {id: $id, name: $name, level: $level, attr_age: $attr_age, attr_location: $attr_location, attr_status: $attr_status, attr_email: $attr_email, attr_phone: $attr_phone})"
        conn.execute(
            query,
            parameters={
                "id": n["id"],
                "name": n["name"],
                "level": n["level"],
                "attr_age": n["attr_age"],
                "attr_location": n["attr_location"],
                "attr_status": n["attr_status"],
                "attr_email": n["attr_email"],
                "attr_phone": n["attr_phone"],
            },
        )

    # Insert Edges
    for parent_id, child_id in edges:
        query = "MATCH (p:Entity {id: $pid}), (c:Entity {id: $cid}) CREATE (p)-[:HAS_CHILD]->(c)"
        conn.execute(query, parameters={"pid": parent_id, "cid": child_id})

    print("数据库初始化成功。")


if __name__ == "__main__":
    # Adjust paths based on where the script is executed from
    current_dir = os.path.dirname(os.path.abspath(__file__))
    DB_PATH = os.path.join(current_dir, "..", "data", "db", "kuzu_db.kuzu")
    TXT_PATH = os.path.join(current_dir, "..", "data", "data", "组织架构.txt")
    init_db()
