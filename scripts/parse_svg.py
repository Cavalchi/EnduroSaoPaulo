import re
import numpy as np
import os

svg_file = "RaceCircuitInterlagos.svg"
if not os.path.exists(svg_file):
    print(f"Error: {svg_file} does not exist in current directory {os.getcwd()}")
    exit(1)

# Read the SVG file
with open(svg_file, "r") as f:
    svg_content = f.read()

# Find the path element's d attribute with word boundary
d_match = re.search(r'\bd="([^"]+)"', svg_content)
if not d_match:
    print("Could not find path d attribute!")
    exit(1)

svg_path = d_match.group(1)
print(f"Path content length: {len(svg_path)}")

# Tokenize: find commands and numbers
tokens = re.findall(r'[a-zA-Z]|[-+]?\d*\.\d+|[-+]?\d+', svg_path)
print(f"Total tokens found: {len(tokens)}")

current_pt = np.array([0.0, 0.0])
path_points = []

i = 0
while i < len(tokens):
    tok = tokens[i]
    if tok == 'm':
        dx = float(tokens[i+1])
        dy = float(tokens[i+2])
        current_pt = current_pt + np.array([dx, dy])
        path_points.append(list(current_pt))
        i += 3
    elif tok == 'c':
        i += 1
        while i < len(tokens) and not tokens[i].isalpha():
            dx1 = float(tokens[i])
            dy1 = float(tokens[i+1])
            dx2 = float(tokens[i+2])
            dy2 = float(tokens[i+3])
            dx3 = float(tokens[i+4])
            dy3 = float(tokens[i+5])
            
            p0 = current_pt.copy()
            p1 = p0 + np.array([dx1, dy1])
            p2 = p0 + np.array([dx2, dy2])
            p3 = p0 + np.array([dx3, dy3])
            
            # Sample at 25 points for smooth curve
            for t in np.linspace(0.0, 1.0, 25)[1:]:
                pt = (1-t)**3 * p0 + 3*(1-t)**2 * t * p1 + 3*(1-t) * t**2 * p2 + t**3 * p3
                path_points.append(list(pt))
                
            current_pt = p3.copy()
            i += 6
    elif tok == 'z':
        if len(path_points) > 0:
            path_points.append(list(path_points[0]))
        i += 1
    else:
        i += 1

print(f"Number of points gathered: {len(path_points)}")
if len(path_points) == 0:
    print("No points gathered!")
    exit(1)

pts = np.array(path_points)
print(f"pts shape: {pts.shape}")

# Flip Y axis
y_max = np.max(pts[:, 1])
pts[:, 1] = y_max - pts[:, 1]

# Scale coordinates to fit nicely (e.g. normalize to -10 to 10 scale)
x_min, x_max = np.min(pts[:, 0]), np.max(pts[:, 0])
y_min, y_max = np.min(pts[:, 1]), np.max(pts[:, 1])

x_mid = (x_min + x_max) / 2.0
y_mid = (y_min + y_max) / 2.0
scale = max(x_max - x_min, y_max - y_min) / 20.0

pts[:, 0] = (pts[:, 0] - x_mid) / scale
pts[:, 1] = (pts[:, 1] - y_mid) / scale

# Save as a python file with coordinate array
output_path = "streamlit/utils/track_data.py"
os.makedirs(os.path.dirname(output_path), exist_ok=True)
with open(output_path, "w", encoding="utf-8") as f:
    f.write('"""\nGenerated track coordinates for Autodromo de Interlagos.\n"""\n\n')
    f.write('TRACK_POINTS = [\n')
    for pt in pts:
        f.write(f'    ({pt[0]:.6f}, {pt[1]:.6f}),\n')
    f.write(']\n')

print(f"Successfully generated {len(pts)} points and wrote to {output_path}!")
print(f"X range: {np.min(pts[:, 0]):.2f} to {np.max(pts[:, 0]):.2f}")
print(f"Y range: {np.min(pts[:, 1]):.2f} to {np.max(pts[:, 1]):.2f}")
