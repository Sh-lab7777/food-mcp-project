import streamlit as st
from openai import OpenAI
import mysql.connector
import json

# ─────────────────────────────────────────────
# Page config
# ─────────────────────────────────────────────
st.set_page_config(page_title="🍽️ Food DB Assistant", page_icon="🍽️", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=DM+Sans:wght@400;500&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; background-color: #0f0e0c; color: #f0ebe0; }
.hero { background: linear-gradient(135deg,#1a1208,#2d1f0a,#3b2a10); border:1px solid #4a3520; border-radius:16px; padding:28px 36px; margin-bottom:24px; }
.hero h1 { font-family:'Playfair Display',serif; font-size:2.2rem; color:#ffa828; margin:0 0 4px 0; }
.hero p { color:#a89070; font-size:.95rem; margin:0; }
section[data-testid="stSidebar"] { background-color:#130f09 !important; border-right:1px solid #2e2014; }
.msg-user { background:linear-gradient(135deg,#a85c00,#c97b1a); color:#fff; padding:12px 18px; border-radius:18px 18px 4px 18px; max-width:72%; font-size:.94rem; margin-left:auto; margin-bottom:8px; }
.msg-bot  { background:#1e1a12; border:1px solid #3a2d1a; color:#f0ebe0; padding:14px 18px; border-radius:4px 18px 18px 18px; max-width:78%; font-size:.94rem; line-height:1.65; margin-bottom:8px; }
.msg-tool { background:#161208; border:1px dashed #4a3a1a; color:#9a8060; padding:6px 14px; border-radius:8px; font-size:.78rem; font-style:italic; margin-bottom:6px; }
.label-user { font-size:.72rem; color:#ffa828; text-align:right; margin-bottom:2px; }
.label-bot  { font-size:.72rem; color:#7a6040; margin-bottom:2px; }
hr { border-color:#2e2014 !important; }
.stTextInput input { background:#1e1a12 !important; border:1px solid #4a3520 !important; border-radius:10px !important; color:#f0ebe0 !important; padding:12px 16px !important; }
.stButton button { background:linear-gradient(135deg,#a85c00,#d4820e) !important; color:white !important; border:none !important; border-radius:10px !important; font-weight:600 !important; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Sidebar config
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    api_key = st.text_input("OpenAI API Key", type="password", placeholder="sk-...")
    db_host = st.text_input("DB Host", value="localhost")
    db_user = st.text_input("DB User", value="root")
    db_pass = st.text_input("DB Password", type="password", value="root")
    db_name = st.text_input("DB Name", value="food_db")
    st.divider()
    st.markdown("### 💡 Try asking")
    examples = [
        "Show all food items",
        "Add item 'Dosa' price 45",
        "Update item 1 name to 'Idli' price 30",
        "Delete item 3",
        "Show all orders",
        "Get details for order 1",
        "Update order 1 status to delivered",
        "Delete order 2",
    ]
    for ex in examples:
        if st.button(ex, use_container_width=True, key=ex):
            st.session_state["quick_prompt"] = ex
    st.divider()
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.display  = []
        st.rerun()

# ─────────────────────────────────────────────
# Session state
# ─────────────────────────────────────────────
if "messages" not in st.session_state: st.session_state.messages = []
if "display"  not in st.session_state: st.session_state.display  = []

# ─────────────────────────────────────────────
# DB helper
# ─────────────────────────────────────────────
def get_db():
    return mysql.connector.connect(
        host=db_host, user=db_user, password=db_pass, database=db_name
    )

# ─────────────────────────────────────────────
# Tool implementations
# ─────────────────────────────────────────────
def get_items():
    db = get_db(); cur = db.cursor(dictionary=True)
    cur.execute("SELECT id, name, price FROM items WHERE deleted=0")
    data = cur.fetchall(); db.close(); return data

def add_item(name, price):
    db = get_db(); cur = db.cursor()
    cur.execute("INSERT INTO items (name,price,deleted) VALUES (%s,%s,0)", (name, price))
    db.commit(); iid = cur.lastrowid; db.close()
    return {"message": "Item added", "item_id": iid}

def update_item(item_id, name, price):
    db = get_db(); cur = db.cursor()
    cur.execute("UPDATE items SET name=%s,price=%s WHERE id=%s", (name, price, item_id))
    db.commit(); db.close(); return {"message": "Item updated"}

def delete_item(item_id):
    db = get_db(); cur = db.cursor()
    cur.execute("UPDATE items SET deleted=1 WHERE id=%s", (item_id,))
    db.commit(); db.close(); return {"message": "Item deleted"}

def get_orders():
    db = get_db(); cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM orders WHERE deleted=0")
    data = cur.fetchall(); db.close(); return data

def add_order(customer_id, address, description, date, payment_type, total, status):
    db = get_db(); cur = db.cursor()
    cur.execute(
        "INSERT INTO orders (customer_id,address,description,date,payment_type,total,status,deleted) VALUES (%s,%s,%s,%s,%s,%s,%s,0)",
        (customer_id, address, description, date, payment_type, total, status)
    )
    db.commit(); oid = cur.lastrowid; db.close()
    return {"message": "Order created", "order_id": oid}

def update_order(order_id, status, total):
    db = get_db(); cur = db.cursor()
    cur.execute("UPDATE orders SET status=%s,total=%s WHERE id=%s", (status, total, order_id))
    db.commit(); db.close(); return {"message": "Order updated"}

def delete_order(order_id):
    db = get_db(); cur = db.cursor()
    cur.execute("UPDATE orders SET deleted=1 WHERE id=%s", (order_id,))
    db.commit(); db.close(); return {"message": "Order deleted"}

def get_order_details(order_id):
    db = get_db(); cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM order_details WHERE order_id=%s", (order_id,))
    data = cur.fetchall(); db.close(); return data

def add_order_detail(order_id, item_id, quantity, price):
    db = get_db(); cur = db.cursor()
    cur.execute("INSERT INTO order_details (order_id,item_id,quantity,price) VALUES (%s,%s,%s,%s)",
                (order_id, item_id, quantity, price))
    db.commit(); db.close(); return {"message": "Order detail added"}

def update_order_detail(detail_id, quantity, price):
    db = get_db(); cur = db.cursor()
    cur.execute("UPDATE order_details SET quantity=%s,price=%s WHERE id=%s", (quantity, price, detail_id))
    db.commit(); db.close(); return {"message": "Order detail updated"}

def delete_order_detail(detail_id):
    db = get_db(); cur = db.cursor()
    cur.execute("DELETE FROM order_details WHERE id=%s", (detail_id,))
    db.commit(); db.close(); return {"message": "Order detail deleted"}

# ─────────────────────────────────────────────
# Tool dispatcher
# ─────────────────────────────────────────────
def run_tool(name, args):
    if name == "get_items":           return get_items()
    if name == "add_item":            return add_item(args["name"], args["price"])
    if name == "update_item":         return update_item(args["item_id"], args["name"], args["price"])
    if name == "delete_item":         return delete_item(args["item_id"])
    if name == "get_orders":          return get_orders()
    if name == "add_order":           return add_order(args["customer_id"],args["address"],args["description"],args["date"],args["payment_type"],args["total"],args["status"])
    if name == "update_order":        return update_order(args["order_id"], args["status"], args["total"])
    if name == "delete_order":        return delete_order(args["order_id"])
    if name == "get_order_details":   return get_order_details(args["order_id"])
    if name == "add_order_detail":    return add_order_detail(args["order_id"],args["item_id"],args["quantity"],args["price"])
    if name == "update_order_detail": return update_order_detail(args["detail_id"],args["quantity"],args["price"])
    if name == "delete_order_detail": return delete_order_detail(args["detail_id"])
    return {"error": "Unknown tool"}

# ─────────────────────────────────────────────
# OpenAI Tool definitions
# ─────────────────────────────────────────────
TOOLS = [
    {"type":"function","function":{"name":"get_items","description":"Get all food items","parameters":{"type":"object","properties":{}}}},
    {"type":"function","function":{"name":"add_item","description":"Add a new food item","parameters":{"type":"object","properties":{"name":{"type":"string"},"price":{"type":"number"}},"required":["name","price"]}}},
    {"type":"function","function":{"name":"update_item","description":"Update food item","parameters":{"type":"object","properties":{"item_id":{"type":"integer"},"name":{"type":"string"},"price":{"type":"number"}},"required":["item_id","name","price"]}}},
    {"type":"function","function":{"name":"delete_item","description":"Soft delete food item","parameters":{"type":"object","properties":{"item_id":{"type":"integer"}},"required":["item_id"]}}},
    {"type":"function","function":{"name":"get_orders","description":"Get all orders","parameters":{"type":"object","properties":{}}}},
    {"type":"function","function":{"name":"add_order","description":"Create new order","parameters":{"type":"object","properties":{"customer_id":{"type":"integer"},"address":{"type":"string"},"description":{"type":"string"},"date":{"type":"string"},"payment_type":{"type":"string"},"total":{"type":"number"},"status":{"type":"string"}},"required":["customer_id","address","description","date","payment_type","total","status"]}}},
    {"type":"function","function":{"name":"update_order","description":"Update order status and total","parameters":{"type":"object","properties":{"order_id":{"type":"integer"},"status":{"type":"string"},"total":{"type":"number"}},"required":["order_id","status","total"]}}},
    {"type":"function","function":{"name":"delete_order","description":"Soft delete order","parameters":{"type":"object","properties":{"order_id":{"type":"integer"}},"required":["order_id"]}}},
    {"type":"function","function":{"name":"get_order_details","description":"Get order details by order id","parameters":{"type":"object","properties":{"order_id":{"type":"integer"}},"required":["order_id"]}}},
    {"type":"function","function":{"name":"add_order_detail","description":"Add item to order","parameters":{"type":"object","properties":{"order_id":{"type":"integer"},"item_id":{"type":"integer"},"quantity":{"type":"integer"},"price":{"type":"number"}},"required":["order_id","item_id","quantity","price"]}}},
    {"type":"function","function":{"name":"update_order_detail","description":"Update order detail","parameters":{"type":"object","properties":{"detail_id":{"type":"integer"},"quantity":{"type":"integer"},"price":{"type":"number"}},"required":["detail_id","quantity","price"]}}},
    {"type":"function","function":{"name":"delete_order_detail","description":"Delete order detail","parameters":{"type":"object","properties":{"detail_id":{"type":"integer"}},"required":["detail_id"]}}},
]

# ─────────────────────────────────────────────
# Hero
# ─────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>🍽️ Food DB Assistant</h1>
  <p>Chat with your database</p>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Chat display
# ─────────────────────────────────────────────
for entry in st.session_state.display:
    role, text = entry["role"], entry["text"]
    if role == "user":
        st.markdown(f'<div class="label-user">You</div><div class="msg-user">{text}</div>', unsafe_allow_html=True)
    elif role == "tool":
        st.markdown(f'<div class="msg-tool">🔧 {text}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="label-bot">🤖 Assistant</div><div class="msg-bot">{text}</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Input row
# ─────────────────────────────────────────────
st.divider()
col1, col2 = st.columns([8, 1])
with col1:
    default_val = st.session_state.pop("quick_prompt", "")
    user_input  = st.text_input("msg", label_visibility="collapsed",
                                 placeholder="Ask about your food database…",
                                 value=default_val, key="chat_input")
with col2:
    send = st.button("Send ➤")

# ─────────────────────────────────────────────
# Agentic loop — OpenAI style
# ─────────────────────────────────────────────
def chat(user_msg):
    client = OpenAI(api_key=api_key)

    st.session_state.messages.append({"role": "user", "content": user_msg})
    st.session_state.display.append({"role": "user", "text": user_msg})

    with st.spinner("Thinking…"):
        messages = list(st.session_state.messages)

        while True:
            resp = client.chat.completions.create(
                model="gpt-4o",
                tools=TOOLS,
                messages=[
                    {"role": "system", "content": "You are a helpful food database assistant. Use tools to read/add/update/delete food items and orders. Always confirm what you did. Format data as markdown tables when listing."},
                    *messages
                ],
            )

            msg = resp.choices[0].message
            tool_calls = msg.tool_calls

            # Show tool names in UI
            if tool_calls:
                names = ", ".join(tc.function.name for tc in tool_calls)
                st.session_state.display.append({"role": "tool", "text": f"Calling: {names}"})

            # No tool calls → final answer
            if not tool_calls:
                final_text = msg.content or "✅ Done."
                messages.append({"role": "assistant", "content": msg.content})
                st.session_state.messages = messages
                st.session_state.display.append({"role": "assistant", "text": final_text})
                break

            # Add assistant message with tool_calls
            messages.append(msg)

            # Execute each tool and append results
            for tc in tool_calls:
                args = json.loads(tc.function.arguments)
                try:
                    result = run_tool(tc.function.name, args)
                except Exception as e:
                    result = {"error": str(e)}

                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": json.dumps(result, default=str),
                })

# ─────────────────────────────────────────────
# Trigger
# ─────────────────────────────────────────────
if send and user_input.strip():
    if not api_key:
        st.error("⚠️ Please enter your OpenAI API Key in the sidebar.")
    else:
        try:
            chat(user_input.strip())
            st.rerun()
        except Exception as e:
            st.error(f"❌ Error: {e}")