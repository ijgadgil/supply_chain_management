import torch
import torch.nn as nn
import torch.nn.functional as F
import torch_geometric
from torch_geometric.nn import GCNConv
import pandas as pd


# Load graph data safely
with torch.serialization.safe_globals([
    torch_geometric.data.data.DataTensorAttr,
    torch_geometric.data.data.DataEdgeAttr,
    torch_geometric.data.storage.GlobalStorage,
]):
    pyg_data = torch.load('product_graph_pyg.pt')


# Load enriched product data with features
df_nodes = pd.read_csv('products_with_features.csv')


# One-hot encode category
categories = pd.get_dummies(df_nodes['category'])


# Normalize numerical columns
for col in ['avg_price', 'promo_fraction', 'avg_quantity']:
    df_nodes[col] = (df_nodes[col] - df_nodes[col].mean()) / df_nodes[col].std()


# Combine features and ensure numeric dtype
features = pd.concat([categories, df_nodes[['avg_price', 'promo_fraction', 'avg_quantity']]], axis=1)
features = features.astype(float)

# Convert to torch tensor and assign to PyG graph data
pyg_data.x = torch.tensor(features.values, dtype=torch.float)


# Load training demand labels
df_demand = pd.read_csv('demand_train.csv')
demand_dict = dict(zip(df_demand['product_id'], df_demand['demand']))


labels = [demand_dict.get(pid, 0) for pid in df_nodes['id']]
pyg_data.y = torch.tensor(labels, dtype=torch.float).unsqueeze(1)


# Define the GNN model
class DemandGCN(nn.Module):
    def __init__(self, input_dim, hidden_dim, output_dim):
        super(DemandGCN, self).__init__()
        self.conv1 = GCNConv(input_dim, hidden_dim)
        self.conv2 = GCNConv(hidden_dim, output_dim)


    def forward(self, x, edge_index):
        x = self.conv1(x, edge_index)
        x = F.relu(x)
        x = self.conv2(x, edge_index)
        return x


# Instantiate model, optimizer, and loss
model = DemandGCN(input_dim=pyg_data.x.shape[1], hidden_dim=32, output_dim=1)
optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
criterion = nn.MSELoss()


device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model.to(device)
pyg_data = pyg_data.to(device)


# Train loop
model.train()
for epoch in range(1, 201):
    optimizer.zero_grad()
    out = model(pyg_data.x.float(), pyg_data.edge_index)
    loss = criterion(out, pyg_data.y)
    loss.backward()
    optimizer.step()


    if epoch % 20 == 0:
        print(f'Epoch {epoch}, Loss: {loss.item():.4f}')


torch.save(model.state_dict(), 'demand_gnn_model_v4.pth')
print("Training completed with enriched features and saved as demand_gnn_model_v4.pth")
