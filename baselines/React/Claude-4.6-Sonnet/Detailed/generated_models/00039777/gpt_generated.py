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
        # Define the parameters
        height = 0.103604
        length = 0.725228
    
        # Calculate vertex coordinates
        v1 = (0, 0)
        v2 = (0.725228, 0)
        v3 = (0.932436, 0.725228/4 + 0.0155)
        v4 = (1.05676, 0.725228/2)
        v5 = (0.932436, 0.725228 - (0.725228/4 + 0.0155))
        v6 = (0.725228, 0.725228)
        v7 = (0, 0.725228)
    
        vertices = [v1, v2, v3, v4, v5, v6, v7]
    
        print("Vertices:")
        for i, v in enumerate(vertices):
            print(f"  v{i+1}: ({v[0]:.6f}, {v[1]:.6f})")
    
        # Create the polygon using the Workplane API
        # Build the profile by drawing lines between vertices
        result = (
            cq.Workplane("XY")
            .moveTo(v1[0], v1[1])
            .lineTo(v2[0], v2[1])
            .lineTo(v3[0], v3[1])
            .lineTo(v4[0], v4[1])
            .lineTo(v5[0], v5[1])
            .lineTo(v6[0], v6[1])
            .lineTo(v7[0], v7[1])
            .close()
            .extrude(height)
        )
    
        # Translate and rotate for proper orientation
        # Center the object at origin first, then rotate
        # The shape spans from x=0 to ~1.05676, y=0 to 0.725228, z=0 to height
        # Translate to center it
        cx = 1.05676 / 2
        cy = 0.725228 / 2
        cz = height / 2
    
        result = result.translate((-cx, -cy, -cz))
    
        # Rotate 90 degrees around X axis to orient properly (Z up)
        result = result.rotate((0, 0, 0), (1, 0, 0), 90)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00039777/gpt_generated.stl')
