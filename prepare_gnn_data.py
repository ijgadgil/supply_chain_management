import pickle
import pandas as pd
import torch
from torch_geometric.utils import from_networkx
import networkx as nx

# Load the graph
with open('product_supply_chain_graph.pkl', 'rb') as f:
    G = pickle.load(f)

# Load product data for node features
df_products = pd.read_csv('products.csv')

# Map categories to integers for node features
categories = df_products['category'].fillna('unknown').unique().tolist()
cat_to_int = {cat: i for i, cat in enumerate(categories)}

# Assign category encoding as node attributes
for node in G.nodes():
    category = df_products.loc[df_products['id'] == node, 'category'].values
    cat_value = category[0] if len(category) > 0 else 'unknown'
    G.nodes[node]['category_enc'] = cat_to_int.get(cat_value, 0)

# Convert NetworkX graph to PyG Data object
pyg_data = from_networkx(G)

# Create node feature tensor with category encoding 
pyg_data.x = torch.tensor([G.nodes[n]['category_enc'] for n in G.nodes()], dtype=torch.long).unsqueeze(1)

print(pyg_data)
print(f"Number of nodes: {pyg_data.num_nodes}")
print(f"Number of edges: {pyg_data.num_edges}")

# Save PyG data for future GNN training
torch.save(pyg_data, 'product_graph_pyg.pt')
print("PyG formatted graph saved as 'product_graph_pyg.pt'")
