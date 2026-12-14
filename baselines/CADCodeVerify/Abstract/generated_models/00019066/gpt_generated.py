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
        width = 10
        length = 15  # 1.5 * width
        base_thickness = 1  # marginal extrusion
        rod_size = 1  # 1x1 mm rod
        rod_height = 3 * length  # 45mm
    
        # Create base rectangle
        base = cq.Workplane("XY").box(length, width, base_thickness, centered=True)
    
        # Calculate corner position (bottom-left when viewed from +Z)
        corner_x = -length / 2 + rod_size / 2
        corner_y = -width / 2 + rod_size / 2
        rod_z = base_thickness / 2 + rod_height / 2  # place rod on top of base
    
        # Create rod at the corner
        rod = (
            cq.Workplane("XY")
            .center(corner_x, corner_y)
            .transformed(offset=(0, 0, rod_z))
            .box(rod_size, rod_size, rod_height, centered=True)
        )
    
        # Combine base and rod
        result = base.union(rod)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00019066/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00019066/gpt_generated.step')
