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
        base_radius = 20
        base_height = 8
        inner_radius = 10
        inner_height = 12
        rect_width = 8
        rect_height = 6
        rect_depth = base_height + 2  # ensure it cuts through
    
        # Base cylinder
        base = cq.Workplane("XY").cylinder(base_height, base_radius)
    
        # Inner cylinder (concentric, taller)
        inner = cq.Workplane("XY").cylinder(inner_height, inner_radius)
    
        # Combine both cylinders (union)
        combined = base.union(inner)
    
        # Rectangle to cut (positioned on right side of center)
        rect_x = inner_radius + (base_radius - inner_radius)/2  # halfway between inner and outer edge
        rect_y = 0
        # To center the rectangle in Z, start the rectangle at z = (base_height - rect_depth)/2
        rect_z_offset = (base_height - rect_depth) / 2
    
        rectangle = (
            cq.Workplane("XY")
            .center(rect_x, rect_y)
            .workplane(offset=rect_z_offset)
            .rect(rect_width, rect_height)
            .extrude(rect_depth)
        )
    
        # Cut rectangle from combined cylinder
        result = combined.cut(rectangle)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00520671/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00520671/gpt_generated.step')
