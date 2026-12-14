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
        # Define parameters
        outer_diameter = 0.702675
        wall_thickness = 0.049281
        inner_diameter = outer_diameter - 2 * wall_thickness
        width = 0.75
    
        # Create outer cylinder
        outer_cylinder = cq.Workplane("XY").cylinder(width, outer_diameter/2)
    
        # Create inner cylinder to subtract (to make it hollow)
        inner_cylinder = cq.Workplane("XY").cylinder(width, inner_diameter/2)
    
        # Create hollow cylinder by subtracting inner from outer
        hollow_cylinder = outer_cylinder.cut(inner_cylinder)
    
        # Create a wedge to cut out a sector
        # For a 90-degree sector, we'll create a right triangle extrusion
        sector_angle = 90  # degrees
        radius = outer_diameter / 2 + 0.1  # Make it slightly larger than the cylinder
        box_size = radius * 2
    
        # Create a box that will cut a quarter of the cylinder
        cutting_wedge = cq.Workplane("XY").box(box_size, box_size, width + 0.1)
    
        # Position the box to cut a clean 90-degree sector
        # Move it so one corner is at the center of the cylinder
        cutting_wedge = cutting_wedge.translate((box_size/2, box_size/2, 0))
    
        # Cut the wedge from the hollow cylinder
        result = hollow_cylinder.cut(cutting_wedge)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00995686/gpt_generated.stl')
