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
        # Dimensions
        outer_diameter = 0.702675
        outer_radius = outer_diameter / 2  # 0.3513375
        wall_thickness = 0.049281
        inner_radius = outer_radius - wall_thickness  # 0.3020565
        width = 0.75  # length of the pipe (along Z axis)
    
        # Create hollow cylinder (pipe) along Z axis
        # Outer cylinder minus inner cylinder
        outer_cyl = cq.Workplane("XY").cylinder(width, outer_radius)
        inner_cyl = cq.Workplane("XY").cylinder(width, inner_radius)
    
        hollow_pipe = outer_cyl.cut(inner_cyl)
    
        # Cut a box-shaped section from the pipe
        # Box dimensions: outer_diameter x outer_diameter x width
        # Position the box to cut out a sector - place it so it removes a portion
        # The box is placed at the edge of the cylinder to cut out a segment
        # Positioning: center the box at x = outer_radius (so it cuts the +X side)
        # The box extends from x=0 to x=outer_diameter in X direction
        # In Y: centered, spanning -outer_radius to +outer_radius
        # In Z: same width as cylinder
    
        cut_box = (
            cq.Workplane("XY")
            .box(outer_diameter, outer_diameter, width, centered=True)
            .translate((outer_radius, 0, 0))
        )
    
        result = hollow_pipe.cut(cut_box)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00995686/gpt_generated.stl')
