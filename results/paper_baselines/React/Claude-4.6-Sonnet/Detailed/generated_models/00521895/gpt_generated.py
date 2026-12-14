import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        length = 1.0
        width = 0.75
        height = 0.75
        cyl_outer_diameter = 0.5
        cyl_outer_radius = cyl_outer_diameter / 2  # 0.25
        wall_thickness = 0.05
        cyl_inner_radius = cyl_outer_radius - wall_thickness  # 0.20
    
        # Create the rectangular prism (box), centered at origin
        box = cq.Workplane("XY").box(length, width, height)
    
        # Create the hollow cylinder centered at the same origin
        # Outer cylinder
        outer_cyl = cq.Workplane("XY").cylinder(height, cyl_outer_radius)
    
        # Inner cylinder (to subtract, making it hollow)
        inner_cyl = cq.Workplane("XY").cylinder(height, cyl_inner_radius)
    
        # Make hollow cylinder by cutting inner from outer
        hollow_cyl = outer_cyl.cut(inner_cyl)
    
        # Union the box with the hollow cylinder
        result = box.union(hollow_cyl)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00521895/gpt_generated.stl')
