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
        height = 0.75
        outer_diameter = 0.078575
        inner_diameter = 0.058318
        cut_diameter = 0.078654
    
        # Create the hollow cylinder
        outer_cylinder = cq.Workplane("XY").circle(outer_diameter/2).extrude(height)
        inner_cylinder = cq.Workplane("XY").circle(inner_diameter/2).extrude(height)
        hollow_cylinder = outer_cylinder.cut(inner_cylinder)
    
        # Create a semi-circular cut shape
        # Create a semi-circular profile on the XZ plane at the middle height
        cut_tool = (cq.Workplane("XZ")
                    .center(0, height/2)  # Position at middle height
                    .moveTo(-cut_diameter/2, 0)
                    .threePointArc((0, cut_diameter/2), (cut_diameter/2, 0))
                    .close()
                    .extrude(outer_diameter))  # Make it thick enough to cut through
    
        # Position the cut tool to go through the cylinder
        # Rotate if needed to get the desired orientation
        result = hollow_cylinder.cut(cut_tool)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00520402/gpt_generated.stl')
