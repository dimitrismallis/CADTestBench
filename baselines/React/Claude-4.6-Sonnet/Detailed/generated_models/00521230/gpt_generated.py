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
        cyl_diameter = 0.02262
        cyl_height = 0.75
        cyl_radius = cyl_diameter / 2
    
        hole_diameter = 0.015476
    
        # Hole positions along Z axis (from bottom)
        # One near top: 0.004167 from top edge
        z_top_hole = cyl_height - 0.004167  # ≈ 0.745833
    
        # Two near bottom:
        z_bottom_hole_1 = 0.06399   # closer to bottom edge
        z_bottom_hole_2 = 0.123228  # slightly further from bottom (closer to center)
    
        # Create the main cylinder centered at origin along Z
        result = (
            cq.Workplane("XY")
            .cylinder(cyl_height, cyl_radius)
        )
    
        # Cut hole near the top
        # The hole goes through the cylinder perpendicular to Z axis (along X direction)
        # We need to work on a plane at the z position of the hole
        # Use YZ plane offset to cut through along X
    
        # Top hole - at z = z_top_hole (cylinder is centered, so z ranges from -0.375 to 0.375)
        # Adjust for centered cylinder: actual z = z_top_hole - cyl_height/2
        z_top_adj = z_top_hole - cyl_height / 2
        z_bot1_adj = z_bottom_hole_1 - cyl_height / 2
        z_bot2_adj = z_bottom_hole_2 - cyl_height / 2
    
        # Cut top hole - drill along X axis at height z_top_adj
        result = (
            result
            .workplane(offset=0)  # reset
        )
    
        # Use a cutting cylinder for each hole (perpendicular to main cylinder axis)
        # Hole 1: near top
        hole_cutter_top = (
            cq.Workplane("YZ")
            .workplane(offset=0)
            .center(0, z_top_adj)
            .circle(hole_diameter / 2)
            .extrude(cyl_radius * 2 + 0.01, both=True)
        )
    
        # Hole 2: near bottom (closer to bottom edge)
        hole_cutter_bot1 = (
            cq.Workplane("YZ")
            .center(0, z_bot1_adj)
            .circle(hole_diameter / 2)
            .extrude(cyl_radius * 2 + 0.01, both=True)
        )
    
        # Hole 3: near bottom (slightly closer to center)
        hole_cutter_bot2 = (
            cq.Workplane("YZ")
            .center(0, z_bot2_adj)
            .circle(hole_diameter / 2)
            .extrude(cyl_radius * 2 + 0.01, both=True)
        )
    
        # Perform boolean cuts
        result = result.cut(hole_cutter_top)
        result = result.cut(hole_cutter_bot1)
        result = result.cut(hole_cutter_bot2)
    
        # Rotate and translate for proper orientation
        # Rotate 90 degrees about X axis so cylinder lies along Y axis
        # Then translate to position it properly
        result = (
            result
            .rotate((0, 0, 0), (1, 0, 0), 90)
            .translate((0, 0, cyl_height / 2))
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00521230/gpt_generated.stl')
