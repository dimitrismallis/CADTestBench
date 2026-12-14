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
        # Parameters (in units)
        base_length = 0.75
        u_width = 0.3
        wall_thickness = 0.1  # inferred reasonable wall thickness
        base_height = 0.15
        wall_height = 0.45
        close_extra = 0.45  # rectangle is wider than U by this amount
    
        # Derived
        close_width = u_width + close_extra
        close_length = wall_thickness  # thickness of the closing rectangle
    
        # The U will be open on the +X side, base centered at origin
    
        # 1. Create the base (solid rectangle)
        base = (
            cq.Workplane("XY")
            .rect(base_length, u_width)
            .extrude(base_height)
        )
    
        # 2. Cut out the U slot from the base (leaving walls)
        inner_length = base_length - 2 * wall_thickness
        inner_width = u_width - 2 * wall_thickness
        base = (
            base.faces(">Z")
            .workplane()
            .rect(inner_length, inner_width)
            .cutBlind(-base_height)
        )
    
        # 3. Create the U walls (extrude up from base)
        # Left wall
        left_wall = (
            cq.Workplane("XY")
            .center(-(base_length - wall_thickness) / 2, 0)
            .rect(wall_thickness, u_width)
            .extrude(wall_height)
        )
        # Right wall
        right_wall = (
            cq.Workplane("XY")
            .center((base_length - wall_thickness) / 2, 0)
            .rect(wall_thickness, u_width)
            .extrude(wall_height)
        )
        # Back wall (bottom of U)
        back_wall = (
            cq.Workplane("XY")
            .center(0, -(u_width - wall_thickness) / 2)
            .rect(base_length - 2 * wall_thickness, wall_thickness)
            .extrude(wall_height)
        )
    
        # 4. Create the closing rectangle at the open end (+X)
        close_rect = (
            cq.Workplane("XY")
            .center((base_length + close_length) / 2, 0)
            .rect(close_length, close_width)
            .extrude(wall_height)
        )
    
        # 5. Combine all parts
        result = base.union(left_wall).union(right_wall).union(back_wall).union(close_rect)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00034256/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00034256/gpt_generated.step')
