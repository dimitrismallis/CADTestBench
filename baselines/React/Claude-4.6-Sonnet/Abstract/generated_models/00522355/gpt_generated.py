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
        outer_radius = 30.0      # outer radius of the large hollow cylinder
        inner_radius = 25.0      # inner radius (wall thickness = 5mm)
        height = 60.0            # height of the cylinder
        tiny_hole_radius = 2.0   # radius of the tiny hole in the center of the bottom
    
        # Step 1: Create the outer cylinder
        result = cq.Workplane("XY").cylinder(height, outer_radius)
    
        # Step 2: Cut the inner cylinder to make it hollow (open top, closed bottom)
        # Cut from the top face downward, leaving the bottom closed
        inner_cut = cq.Workplane("XY").workplane(offset=height / 2).circle(inner_radius).extrude(height - 5.0)
        # Actually, let's do it more carefully:
        # The cylinder is centered at z=0, so it goes from z=-30 to z=30
        # We want to hollow it out from the top, leaving a bottom wall of ~5mm
        # Bottom of cylinder is at z = -height/2 = -30
        # We want inner cavity from z = (-30 + 5) = -25 up to z = 30 (top)
    
        # Create inner hollow from top, leaving 5mm bottom wall
        bottom_wall = 5.0
        cavity_height = height - bottom_wall  # 55mm cavity
    
        # The cavity starts at z = -height/2 + bottom_wall = -25
        # and goes up to z = height/2 = 30
        # Center of cavity is at z = (-25 + 30) / 2 = 2.5
        cavity_center_z = (-height / 2 + bottom_wall + height / 2) / 2
    
        inner_cavity = (
            cq.Workplane(cq.Plane(origin=(0, 0, cavity_center_z), normal=(0, 0, 1)))
            .cylinder(cavity_height, inner_radius)
        )
    
        result = result.cut(inner_cavity)
    
        # Step 3: Create a tiny hole in the center of the bottom
        # Bottom face is at z = -height/2 = -30
        # We drill a tiny hole through the bottom wall (5mm thick)
        result = (
            result
            .faces("<Z")
            .workplane()
            .circle(tiny_hole_radius)
            .cutBlind(bottom_wall)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00522355/gpt_generated.stl')
