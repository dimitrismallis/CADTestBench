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
        diameter = 30  # Distance between opposite vertices
        height = 15    # Extrusion height
        fillet_radius = 2  # Edge rounding
    
        # Create and extrude octagon
        octagon = (
            cq.Workplane("XY")
            .polygon(8, diameter)  # 8 sides
            .extrude(height)
            .edges("|Z")           # Select vertical edges
            .fillet(fillet_radius) # Round the edges
        )
        return octagon
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00670441/gpt_generated.stl')
