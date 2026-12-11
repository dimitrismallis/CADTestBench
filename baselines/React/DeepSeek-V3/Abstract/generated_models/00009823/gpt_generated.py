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
        # Parameters
        num_sides = 6          # Hexagon has 6 sides
        diameter = 20.0        # Distance between opposite sides
        thickness = 5.0        # Height of the hexagon
        edge_radius = 1.0      # Radius for edge fillet
    
        # Create hexagon
        hexagon = (
            cq.Workplane("XY")
            .polygon(num_sides, diameter)
            .extrude(thickness)
            .edges("|Z")       # Select vertical edges
            .fillet(edge_radius)  # Soften the edges
        )
        return hexagon
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00009823/gpt_generated.stl')
