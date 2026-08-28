import pandas as pd
import networkx as nx
import pickle

# Load CSVs
df_products = pd.read_csv('products.csv')
df_orders = pd.read_csv('orders.csv')

# Create an undirected graph
G = nx.Graph()

# Add nodes with product attributes
for _, row in df_products.iterrows():
    G.add_node(row['id'], name=row['name'], category=row['category'])

# Group products by the same order id
order_groups = df_orders.groupby('order_id')['product_id'].apply(list)

# Add edges between products appearing together in the same orders
for prod_list in order_groups:
    for i in range(len(prod_list)):
        for j in range(i + 1, len(prod_list)):
            p1, p2 = prod_list[i], prod_list[j]
            if G.has_node(p1) and G.has_node(p2):
                if G.has_edge(p1, p2):
                    G[p1][p2]['weight'] += 1
                else:
                    G.add_edge(p1, p2, weight=1)

# Save graph using pickle (recommended for your NetworkX setup)
with open('product_supply_chain_graph.pkl', 'wb') as f:
    pickle.dump(G, f)

print("Graph constructed and saved as 'product_supply_chain_graph.pkl'.")
