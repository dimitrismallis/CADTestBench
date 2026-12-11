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
        top_width = 30.0
        top_length = 90.0
        top_depth = 30.0
        wall_thickness = 3.0
    
        leg_width = 10.0
        leg_length = 30.0
        leg_height = 60.0
    
        rod_diameter = 8.0  # marginally less than leg width
        rod_clearance = 2.0  # distance from bottom of legs
    
        # --- Upper hollow box (workbench top) ---
        top = (
            cq.Workplane("XY")
            .box(top_length, top_width, top_depth, centered=(True, True, False))
            .faces(">Z")
            .shell(-wall_thickness)
        )
    
        # --- Legs ---
        # Left leg position (centered under left side)
        leg_y = 0
        leg_z = -leg_height
        leg_x_offset = (top_length / 2) - (leg_length / 2)
    
        left_leg = (
            cq.Workplane("XY")
            .box(leg_length, leg_width, leg_height, centered=(True, True, False))
            .translate((-leg_x_offset, 0, leg_z))
        )
    
        right_leg = (
            cq.Workplane("XY")
            .box(leg_length, leg_width, leg_height, centered=(True, True, False))
            .translate((leg_x_offset, 0, leg_z))
        )
    
        # --- Rod connecting legs ---
        rod_length = top_length - leg_length  # span between inner faces of legs
        rod_z = -leg_height + (rod_diameter / 2) + rod_clearance
        rod = (
            cq.Workplane("XY")
            .center(0, 0)
            .workplane(offset=rod_z)
            .cylinder(rod_length, rod_diameter / 2, centered=(True, True, False))
            .rotate((0,0,0), (0,1,0), 90)  # align along X axis
        )
    
        # --- Assemble ---
        result = top.union(left_leg).union(right_leg).union(rod)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00851553/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00851553/gpt_generated.step')
