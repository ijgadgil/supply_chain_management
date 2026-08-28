import torch
import torch.nn.functional as F
import torch_geometric
from torch_geometric.nn import GCNConv
import pandas as pd

# Define the same model class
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

# Safe load graph data again with necessary safe globals
with torch.serialization.safe_globals([
    torch_geometric.data.data.DataTensorAttr,
    torch_geometric.data.data.DataEdgeAttr,
    torch_geometric.data.storage.GlobalStorage,
]):
    pyg_data = torch.load('product_graph_pyg.pt')

# Load demand labels CSV for true demand
df_demand = pd.read_csv('product_demand.csv')
demand_dict = dict(zip(df_demand['product_id'], df_demand['demand']))

# Prepare labels tensor aligned with node ids
labels = []
num_nodes = pyg_data.num_nodes
for idx in range(num_nodes):
    demand = demand_dict.get(idx + 1, 0)
    labels.append(demand)
pyg_data.y = torch.tensor(labels, dtype=torch.float).unsqueeze(1)

# Load and prepare model
model = DemandGCN(input_dim=pyg_data.x.shape[1], hidden_dim=32, output_dim=1)
model.load_state_dict(torch.load('demand_gnn_model.pth'))

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model.to(device)
pyg_data = pyg_data.to(device)
model.eval()

# Predict
with torch.no_grad():
    preds = model(pyg_data.x.float(), pyg_data.edge_index).cpu()

# Evaluate basic metrics e.g., RMSE
true = pyg_data.y.cpu()
rmse = torch.sqrt(torch.mean((preds - true)**2))

print(f"RMSE on all nodes: {rmse.item():.4f}")

# Show some example predictions
for i in range(min(10, len(preds))):
    print(f"Node {i+1}: Predicted={preds[i].item():.2f}, Actual={true[i].item():.2f}")
