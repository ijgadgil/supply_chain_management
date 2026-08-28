import torch
import torch.nn.functional as F
import torch_geometric
from torch_geometric.nn import GCNConv
import pandas as pd

# Define same model structure
class DemandGCN(torch.nn.Module):
    def __init__(self, input_dim, hidden_dim, output_dim):
        super(DemandGCN, self).__init__()
        self.conv1 = GCNConv(input_dim, hidden_dim)
        self.conv2 = GCNConv(hidden_dim, output_dim)

    def forward(self, x, edge_index):
        x = self.conv1(x, edge_index)
        x = F.relu(x)
        x = self.conv2(x, edge_index)
        return x

# Safely load graph with allowed PyG classes
with torch.serialization.safe_globals([
    torch_geometric.data.data.DataTensorAttr,
    torch_geometric.data.data.DataEdgeAttr,
    torch_geometric.data.storage.GlobalStorage,
]):
    pyg_data = torch.load('product_graph_pyg.pt')

# Load product nodes data for label alignment
df_nodes = pd.read_csv('products.csv')
df_demand = pd.read_csv('demand_test.csv')

# Map product_id to demand for test set
demand_dict = dict(zip(df_demand['product_id'], df_demand['demand']))

# Create labels tensor aligned to node order in products.csv
labels = [demand_dict.get(pid, 0) for pid in df_nodes['id']]
pyg_data.y = torch.tensor(labels, dtype=torch.float).unsqueeze(1)

# Load trained model weights for v3
model = DemandGCN(input_dim=pyg_data.x.shape[1], hidden_dim=32, output_dim=1)
model.load_state_dict(torch.load('demand_gnn_model_v3.pth'))

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model.to(device)
pyg_data = pyg_data.to(device)

model.eval()
with torch.no_grad():
    preds = model(pyg_data.x.float(), pyg_data.edge_index).cpu()

true = pyg_data.y.cpu()

# Calculate RMSE error
rmse = torch.sqrt(torch.mean((preds - true)**2))
print(f"RMSE on test set: {rmse.item():.4f}")

# Print example predicted vs actual demand for first 10 nodes
for i in range(min(10, len(preds))):
    print(f"Node {i+1} (Product ID {df_nodes['id'][i]}): Predicted={preds[i].item():.2f}, Actual={true[i].item():.2f}")
