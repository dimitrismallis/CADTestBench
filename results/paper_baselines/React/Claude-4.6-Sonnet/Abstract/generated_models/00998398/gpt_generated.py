import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Define irregular pentagon vertices
        # Bottom edge is the shortest edge
        # Vertices listed in order (counterclockwise)
        v0 = (0, 0)       # bottom left
        v1 = (3, 0)       # bottom right  → bottom edge length = 3 (shortest)
        v2 = (5.5, 4.5)   # right
        v3 = (2.0, 7.5)   # top
        v4 = (-1.5, 5.0)  # left
    
        # Compute edge lengths to verify bottom is shortest
        def edge_len(a, b):
            return math.sqrt((b[0]-a[0])**2 + (b[1]-a[1])**2)
    
        edges = [
            edge_len(v0, v1),  # bottom
            edge_len(v1, v2),  # right-lower
            edge_len(v2, v3),  # right-upper
            edge_len(v3, v4),  # top-left
            edge_len(v4, v0),  # left
        ]
        print("Edge lengths:", [f"{e:.2f}" for e in edges])
    
        # Height of pentagon = max Y coordinate
        pentagon_height = max(v0[1], v1[1], v2[1], v3[1], v4[1])
        extrude_depth = pentagon_height * 1.9  # almost 2x the height
        print(f"Pentagon height: {pentagon_height}, Extrude depth: {extrude_depth:.2f}")
    
        # Build the pentagon using the Fluent API with lineTo
        result = (
            cq.Workplane("XY")
            .moveTo(v0[0], v0[1])
            .lineTo(v1[0], v1[1])
            .lineTo(v2[0], v2[1])
            .lineTo(v3[0], v3[1])
            .lineTo(v4[0], v4[1])
            .close()
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00998398/gpt_generated.stl')
