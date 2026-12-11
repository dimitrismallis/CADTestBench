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
        height = 0.75
        outer_diameter = 0.533654
        wall_thickness = 0.017308
        inner_diameter = outer_diameter - 2 * wall_thickness
    
        tiny_hole_diameter = 0.090144
        tiny_hole_depth = 0.034616
    
        # Create outer cylinder
        outer_cylinder = cq.Workplane("XY").circle(outer_diameter/2).extrude(height)
    
        # Create inner cylinder to make it hollow
        inner_cylinder = cq.Workplane("XY").circle(inner_diameter/2).extrude(height)
    
        # Subtract inner cylinder from outer cylinder to create hollow cylinder
        hollow_cylinder = outer_cylinder.cut(inner_cylinder)
    
        # Close off the bottom of the cylinder with a solid circle/disk
        bottom_cap = cq.Workplane("XY").circle(outer_diameter/2).extrude(0.01)
    
        # Union the bottom cap with the hollow cylinder
        capped_cylinder = hollow_cylinder.union(bottom_cap)
    
        # Create a tiny hollow circle (hole) in the middle of the bottom
        # Position it at the bottom center (Z=0) with specified depth
        tiny_hole = cq.Workplane("XY").circle(tiny_hole_diameter/2).extrude(tiny_hole_depth)
        final_result = capped_cylinder.cut(tiny_hole)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00522355/gpt_generated.stl')
