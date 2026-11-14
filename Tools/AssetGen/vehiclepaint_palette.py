"""The vehicle paint colours, shared by vehiclepaint_import_ue.py and vehiclepaint_preview_ue.py.
name: (paint colour, linear; metallic or None). Common car paints."""
PALETTE = {
    "White": ((0.62, 0.62, 0.60), None),
    "Silver": ((0.42, 0.43, 0.44), 0.65),
    "Black": ((0.012, 0.012, 0.013), None),
    "Red": ((0.45, 0.02, 0.02), None),
    "Maroon": ((0.17, 0.008, 0.012), None),
    "Navy": ((0.005, 0.009, 0.04), None),   # (0.01, 0.025, 0.12) read as royal blue
    "Beige": ((0.42, 0.34, 0.22), None),
}
SKIP = {"SportsCar": {"Red"}, "BoxTruckCab": {"White"}, "BoxTruckBox": {"White"}}   # their own colour already
