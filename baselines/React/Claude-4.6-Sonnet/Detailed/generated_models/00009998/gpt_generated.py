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
        rect_length = 0.333333
        rect_width = 0.066667
        rect_height = 0.083333
    
        cyl_radius = 0.022222
        cyl_height = 0.666667
    
        # Create the extruded rectangle (centered at origin)
        rect = cq.Workplane("XY").box(rect_length, rect_width, rect_height)
    
        # Position the cylinder on one side (near one end along the length)
        # Place it close to the edge: x position near -length/2 + some offset
        # Center in width direction (y=0)
        # The cylinder sits on top of the rectangle, so z starts at rect_height/2
    
        # Position close to one edge along the length
        # "very close to the edge" - place cylinder center near the end
        # x offset: -rect_length/2 + cyl_radius (just touching the edge)
        cyl_x = -rect_length / 2 + cyl_radius
        cyl_y = 0.0
        cyl_z_bottom = rect_height / 2  # top surface of rectangle
        cyl_z_center = cyl_z_bottom + cyl_height / 2
    
        # Create cylinder
        cylinder = cq.Workplane("XY").workplane(offset=cyl_z_bottom).circle(cyl_radius).extrude(cyl_height)
    
        # Move cylinder to position
        cylinder = cylinder.translate((cyl_x, cyl_y, 0))
    
        # Combine rectangle and cylinder
        result = rect.union(cylinder)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00009998/gpt_generated.stl')
