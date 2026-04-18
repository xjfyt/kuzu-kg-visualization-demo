import os
import kuzu
import pandas as pd
import streamlit as st
from neo4j_viz import Node, Relationship, VisualizationGraph


DB_PATH = "./data/db/kuzu_db.kuzu"

st.set_page_config(layout="wide", page_title="组织架构图谱：Kuzu + neo4j-viz")

st.title("组织架构知识图谱")
st.markdown("使用 **Kuzu** 和 **neo4j-viz** 进行组织架构结构的可视化展示。")

# Clear cache to ensure we get the fresh DB instance
st.cache_resource.clear()


@st.cache_resource
def get_connection():
    db = kuzu.Database(DB_PATH)
    return kuzu.Connection(db)


if not os.path.exists(DB_PATH):
    st.warning("未找到数据库，请运行 `python scripts/init_org_db.py` 进行初始化。")
else:
    conn = get_connection()

    try:
        # Query Data from Kuzu
        # Retrieve all Entities
        query_nodes = "MATCH (e:Entity) RETURN e.id AS id, e.name AS name, e.level AS level, e.attr_age AS age, e.attr_location AS location, e.attr_status AS status, e.attr_email AS email, e.attr_phone AS phone"
        entities_df = conn.execute(query_nodes).get_as_df()

        # Retrieve Relationships
        query_edges = "MATCH (a:Entity)-[r:HAS_CHILD]->(b:Entity) RETURN a.id AS source, b.id AS target"
        rels_df = conn.execute(query_edges).get_as_df()

        viz_nodes = []
        # Define some colors for different levels in the hierarchy
        colors = ["#FFB3BA", "#FFDFBA", "#FFFFBA", "#BAFFC9", "#BAE1FF", "#E6B3FF"]

        for _, row in entities_df.iterrows():
            level = int(row["level"]) if not pd.isna(row["level"]) else 0
            color = colors[level % len(colors)]
            caption = row["name"]

            # Nodes with properties get a special indicator
            has_props = bool(row["age"])  # Since age is empty string if not set
            props = {"名称": row["name"], "层级": level}
            if has_props:
                caption = f"★ {caption}"
                size = 25
                props.update(
                    {
                        "年龄": row["age"],
                        "地点": row["location"],
                        "状态": row["status"],
                        "邮箱": row["email"],
                        "电话": row["phone"],
                    }
                )
            else:
                size = 15

            # Pass properties to Node so neo4j-viz can display them in the sidebar
            viz_nodes.append(
                Node(
                    id=row["id"],
                    caption=caption,
                    size=size,
                    color=color,
                    properties=props,
                )
            )

        viz_rels = []
        for _, row in rels_df.iterrows():
            viz_rels.append(
                Relationship(
                    source=row["source"], target=row["target"], caption="HAS_CHILD"
                )
            )

        # Create VisualizationGraph
        VG = VisualizationGraph(nodes=viz_nodes, relationships=viz_rels)

        # Render Visualization
        st.subheader("图谱可视化")
        st.markdown("★ 表示被随机分配了额外属性的节点。")
        # VG.render() returns an IPython.display.HTML object
        html_obj = VG.render()
        st.iframe(html_obj.data, height=700)

        # Display the raw DataFrames for context
        st.subheader("来自 Kuzu 的原始数据")

        tab1, tab2, tab3 = st.tabs(["所有节点", "带属性的节点", "关系表"])

        with tab1:
            st.dataframe(entities_df, width="stretch")

        with tab2:
            props_df = entities_df[entities_df["age"] != ""]
            st.dataframe(props_df, width="stretch")

        with tab3:
            st.dataframe(rels_df, width="stretch")

    except Exception as e:
        st.error(f"查询数据出错: {e}")
