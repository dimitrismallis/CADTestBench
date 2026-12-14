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
        outer_radius = 30
        height = 40
        wall_thickness = 3
        bottom_thickness = 4
        rod_radius = 2.5
        rod_offset_from_top = 5  # distance from top edge to rod center
        rod_extra_length = 10    # how much longer than bucket diameter
    
        # --- Bucket Outer Cylinder ---
        bucket = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .extrude(height)
        )
    
        # --- Hollow Out (leave bottom) ---
        inner_radius = outer_radius - wall_thickness
        hollow_height = height - bottom_thickness
        bucket = (
            bucket
            .faces(">Z").workplane()
            .circle(inner_radius)
            .cutBlind(-hollow_height)
        )
    
        # --- Horizontal Rod ---
        rod_length = 2 * outer_radius + rod_extra_length
        rod_y = 0
        rod_z = height - rod_offset_from_top
        # Draw rod on YZ plane, extrude along X, then move to correct Z
        rod = (
            cq.Workplane("YZ")
            .center(0, rod_z)
            .circle(rod_radius)
            .extrude(rod_length)
            .translate((-rod_length/2, 0, 0))  # center rod along X
        )
    
        # --- Combine ---
        result = bucket.union(rod)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997428/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997428/gpt_generated.step')
