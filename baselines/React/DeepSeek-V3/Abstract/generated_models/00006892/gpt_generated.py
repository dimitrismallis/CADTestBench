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
        # Create a long rectangular prism
        prism = cq.Workplane("XY").box(100, 20, 10)  # 100mm long, 20mm wide, 10mm tall
    
        # Create semi-circle cutting tool
        cutting_tool = (
            cq.Workplane("YZ")  # Work on YZ plane to cut along X axis
            .moveTo(0, 5)       # Center at mid-height of prism (5mm up)
            .hLine(5)           # Start at right edge of semi-circle
            .threePointArc((0, 10), (-5, 5))  # Create semi-circle arc
            .close()            # Close the shape with a line back to start
            .extrude(100, both=True)  # Extrude through entire length
        )
    
        # Cut the semi-circle from the prism
        final_result = prism.cut(cutting_tool)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00006892/gpt_generated.stl')
