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
        cyl1_height = 0.248985
        cyl1_diameter = 0.192096
    
        cyl2_height = 0.220645
        cyl2_diameter = 0.13302
    
        cyl3_height = 0.070261
        cyl3_diameter = 0.250707
    
        cutout_diameter = 0.098666
        total_height = cyl1_height + cyl2_height + cyl3_height  # 0.539891
    
        # Create first cylinder starting at origin (z=0)
        cyl1 = cq.Workplane("XY").circle(cyl1_diameter/2).extrude(cyl1_height)
    
        # Create second cylinder extending downward from the base of the first cylinder
        # Position workplane at the base of cylinder 1 (z=0) and extrude downward
        cyl2 = cq.Workplane("XY").circle(cyl2_diameter/2).extrude(-cyl2_height)
    
        # Create third cylinder extending upward from the top of the first cylinder
        # Position workplane at the top of cylinder 1 (z=cyl1_height) and extrude upward
        cyl3 = cq.Workplane("XY", origin=(0, 0, cyl1_height)).circle(cyl3_diameter/2).extrude(cyl3_height)
    
        # Union all three cylinders
        result = cyl1.union(cyl2).union(cyl3)
    
        # Create cutout through the entire assembly
        # The assembly spans from z=-cyl2_height to z=cyl1_height+cyl3_height
        total_assembly_height = cyl2_height + cyl1_height + cyl3_height
        cutout = cq.Workplane("XY").circle(cutout_diameter/2).extrude(total_assembly_height)
    
        # Position the cutout to span the entire assembly
        # The bottom of the assembly is at z=-cyl2_height
        # The cutout needs to start at that position
        cutout = cutout.translate((0, 0, -cyl2_height))
    
        # Subtract the cutout from the result
        final_result = result.cut(cutout)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00003763/gpt_generated.stl')
