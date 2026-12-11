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
        outer_diameter = 0.078575
        inner_diameter = 0.058318
        cut_diameter = 0.078654
    
        # Create hollow cylinder
        cylinder = (
            cq.Workplane("XY")
            .circle(outer_diameter/2)
            .circle(inner_diameter/2)
            .extrude(height)
        )
    
        # Create semi-circular cutting tool centered on cylinder
        cut_tool = (
            cq.Workplane("YZ")
            .workplane(offset=-outer_diameter)  # Start cutting tool centered on cylinder
            .moveTo(0, height/2)  # Center vertically
            .circle(cut_diameter/2)
            .extrude(outer_diameter*2)  # Make sure it's long enough to cut through
            .faces(">X")
            .workplane()
            .split(keepTop=False, keepBottom=True)  # Keep only the bottom half
        )
    
        # Rotate cutting tool 90° around Y-axis to make it perpendicular to cylinder
        cut_tool = cut_tool.rotate((0,0,0), (0,1,0), 90)
    
        # Perform the cut
        result = cylinder.cut(cut_tool)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00520402/gpt_generated.stl')
