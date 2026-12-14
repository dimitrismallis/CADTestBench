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
        # Base dimensions
        base_width = 100
        base_height = 50  # width is twice height
        base_depth = 5
    
        # Wall dimensions
        wall_thickness = 5
        wall_height = 40
        fillet_radius = 3
    
        # Create base
        base = (
            cq.Workplane("XY")
            .rect(base_width, base_height)
            .extrude(base_depth)
        )
    
        # Create walls as a separate solid
        walls = (
            cq.Workplane("XY")
            .rect(base_width, base_height)
            .rect(base_width - 2*wall_thickness, base_height - 2*wall_thickness)
            .extrude(wall_height)
            .edges("|Z").fillet(fillet_radius)  # Fillet vertical edges
        )
    
        # Move walls on top of base and combine
        walls = walls.translate((0, 0, base_depth))
        box = base.union(walls)
    
        return box
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00998749/gpt_generated.stl')
