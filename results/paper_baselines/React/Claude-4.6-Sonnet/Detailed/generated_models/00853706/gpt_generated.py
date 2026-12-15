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
        # Layer 1: Bottom hexagon
        # side_length = 1.15342, so circumscribed circle diameter = 2 * 1.15342
        s1 = 1.15342
        h1 = 0.249723
    
        # Layer 2: Second hexagon
        s2 = 0.865066
        h2 = 0.199778
    
        # Layer 3: Third hexagon
        s3 = 0.576711
        h3 = 0.099889
    
        # Layer 4: Triangle
        r4 = 0.228054  # effective radius (circumscribed circle radius)
        h4 = 0.079911
    
        # Rotation angles to avoid vertex alignment
        rot1 = 0    # base rotation for hex1
        rot2 = 15   # rotated 15 degrees for hex2
        rot3 = 30   # rotated 30 degrees for hex3
        rot4 = 45   # rotated 45 degrees for triangle
    
        # Build layer 1: hexagon at z=0
        z0 = 0
        layer1 = (
            cq.Workplane("XY")
            .polygon(6, 2 * s1, forConstruction=False)
            .extrude(h1)
        )
        # Rotate layer1 by rot1 (0 degrees, no rotation needed)
    
        # Build layer 2: hexagon on top of layer1
        z1 = h1
        layer2 = (
            cq.Workplane(cq.Plane(origin=(0, 0, z1), xDir=(1, 0, 0), normal=(0, 0, 1)))
            .polygon(6, 2 * s2, forConstruction=False)
            .extrude(h2)
            .rotate((0, 0, 0), (0, 0, 1), rot2)
        )
    
        # Build layer 3: hexagon on top of layer2
        z2 = z1 + h2
        layer3 = (
            cq.Workplane(cq.Plane(origin=(0, 0, z2), xDir=(1, 0, 0), normal=(0, 0, 1)))
            .polygon(6, 2 * s3, forConstruction=False)
            .extrude(h3)
            .rotate((0, 0, 0), (0, 0, 1), rot3)
        )
    
        # Build layer 4: triangle on top of layer3
        z3 = z2 + h3
        layer4 = (
            cq.Workplane(cq.Plane(origin=(0, 0, z3), xDir=(1, 0, 0), normal=(0, 0, 1)))
            .polygon(3, 2 * r4, forConstruction=False)
            .extrude(h4)
            .rotate((0, 0, 0), (0, 0, 1), rot4)
        )
    
        # Combine all layers
        result = layer1.union(layer2).union(layer3).union(layer4)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00853706/gpt_generated.stl')
