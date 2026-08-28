import torch
import torch.nn as nn
import torch.nn.functional as F
import torch_geometric
from torch_geometric.nn import GCNConv
import pandas as pd


# Load graph data safely with PyG allowed classes
with torch.serialization.safe_globals([
    torch_geometric.data.data.DataTensorAttr,
    torch_geometric.data.data.DataEdgeAttr,
    torch_geometric.data.storage.GlobalStorage,
]):
    pyg_data = torch.load('product_graph_pyg.pt')


# Load product nodes data
df_nodes = pd.read_csv('products.csv')


# Load train demand labels data
df_demand = pd.read_csv('demand_train.csv')


# Create mapping from product_id to demand
demand_dict = dict(zip(df_demand['product_id'], df_demand['demand']))


# Generate labels aligned by node order from products.csv
labels = []
for product_id in df_nodes['id']:
    labels.append(demand_dict.get(product_id, 0))
    
pyg_data.y = torch.tensor(labels, dtype=torch.float).unsqueeze(1)


# Define GNN Model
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


# Instantiate and prepare model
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


torch.save(model.state_dict(), 'demand_gnn_model_v3.pth')
print("Training completed with correct label alignment and saved as demand_gnn_model_v3.pth")
