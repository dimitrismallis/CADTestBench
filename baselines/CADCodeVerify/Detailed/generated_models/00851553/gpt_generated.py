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
        # --- Parameters ---
        tabletop_length = 1.05974
        tabletop_width = 0.362338
        tabletop_thickness = tabletop_width  # as per prompt
    
        inner_length = 0.954546
        inner_width = 0.261039
        inner_depth = 0.314632
    
        leg_length = 0.041039
        leg_width = 0.136796
        leg_height = 0.314632
    
        rod_diameter = 0.108522
        # The legs are placed at the left/right edges, so the rod spans between their centers
        leg_x_offset = (tabletop_length/2) - (leg_length/2)
        rod_length = 2 * leg_x_offset
    
        # --- Tabletop (outer box) ---
        tabletop = (
            cq.Workplane("XY")
            .box(tabletop_length, tabletop_width, tabletop_thickness, centered=True)
        )
    
        # --- Hollow out the tabletop ---
        tabletop = (
            tabletop
            .faces(">Z")
            .workplane()
            .center(0, 0)
            .rect(inner_length, inner_width)
            .cutBlind(-inner_depth)
        )
    
        # --- Legs ---
        leg_y_offset = 0  # centered in Y
        leg_z_offset = -(tabletop_thickness/2) - (leg_height/2)  # attached to bottom
    
        leg_left = (
            cq.Workplane("XY")
            .center(-leg_x_offset, leg_y_offset)
            .box(leg_length, leg_width, leg_height, centered=True)
            .translate((0, 0, leg_z_offset))
        )
    
        leg_right = (
            cq.Workplane("XY")
            .center(leg_x_offset, leg_y_offset)
            .box(leg_length, leg_width, leg_height, centered=True)
            .translate((0, 0, leg_z_offset))
        )
    
        # --- Rod ---
        # The rod connects the bottom of the legs, near their base
        rod_z = -(tabletop_thickness/2) - leg_height + (rod_diameter/2) + 0.01  # 0.01 units above the very bottom
        rod = (
            cq.Workplane("YZ")
            .center(0, 0)
            .workplane(offset=rod_z)
            .cylinder(rod_length, rod_diameter/2, centered=True)
        )
    
        # --- Assemble ---
        result = tabletop.union(leg_left).union(leg_right).union(rod)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00851553/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00851553/gpt_generated.step')
