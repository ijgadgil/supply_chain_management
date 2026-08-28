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

# Load enriched products and test demand data
df_nodes = pd.read_csv('products_with_features.csv')
df_demand = pd.read_csv('demand_test.csv')

# Uncommenting this breaks the graph feature-structure shape mapping:
# df_nodes = df_nodes[df_nodes['id'].isin(df_demand['product_id'])].reset_index(drop=True)

# One-hot encode 'category'
categories = pd.get_dummies(df_nodes['category'])

# Normalize numerical columns
for col in ['avg_price', 'promo_fraction', 'avg_quantity']:
    df_nodes[col] = (df_nodes[col] - df_nodes[col].mean()) / df_nodes[col].std()

# Combine features and convert to torch tensor
features = pd.concat([categories, df_nodes[['avg_price', 'promo_fraction', 'avg_quantity']]], axis=1)
features = features.astype(float)
pyg_data.x = torch.tensor(features.values, dtype=torch.float)

# Map demand labels aligned to product nodes
demand_dict = dict(zip(df_demand['product_id'], df_demand['demand']))
labels = [demand_dict.get(pid, 0) for pid in df_nodes['id']]
pyg_data.y = torch.tensor(labels, dtype=torch.float).unsqueeze(1)

# Load trained model v4 weights
model = DemandGCN(input_dim=pyg_data.x.shape[1], hidden_dim=32, output_dim=1)
model.load_state_dict(torch.load('demand_gnn_model_v4.pth'))

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model.to(device)
pyg_data = pyg_data.to(device)

model.eval()
with torch.no_grad():
    preds = model(pyg_data.x.float(), pyg_data.edge_index).cpu()

true = pyg_data.y.cpu()

# Mask to evaluate only nodes with non-zero demand
mask = (true.squeeze() > 0)
masked_preds = preds[mask]
masked_true = true[mask]

if masked_true.size(0) > 0:
    rmse = torch.sqrt(torch.mean((masked_preds - masked_true)**2))
    print(f"RMSE on test set (non-zero demand nodes): {rmse.item():.4f}")
else:
    print("No non-zero demand nodes present for evaluation.")

# Print example predicted vs actual for first 10 nodes with non-zero demand
count = 0
for i in range(len(preds)):
    if mask[i]:
        print(f"Node {count+1} (Product ID {df_nodes['id'][i]}): Predicted={preds[i].item():.2f}, Actual={true[i].item():.2f}")
        count += 1
        if count == 10:
            break
