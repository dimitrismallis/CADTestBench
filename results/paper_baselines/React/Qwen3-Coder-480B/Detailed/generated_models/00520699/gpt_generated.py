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
        bulb_diameter = 0.15
        bulb_height = 0.0375
        stem_length = 0.691425
        stem_width = 0.093715
        stem_height = 0.02625
    
        # Create the bulb (cylinder)
        bulb = cq.Workplane("XY").circle(bulb_diameter/2).extrude(bulb_height)
    
        # Create the stem and position it on top of the bulb, centered
        stem = (
            cq.Workplane("XY")
            .workplane(offset=bulb_height)  # Move workplane to top of bulb
            .center(0, 0)  # Ensure we're centered
            .rect(stem_length, stem_width)
            .extrude(stem_height)
        )
    
        # Combine bulb and stem
        thermometer = bulb.union(stem)
    
        # Rotate the entire assembly 90 degrees around Y axis to make it horizontal
        # This will orient the thermometer horizontally as is typical
        result = thermometer.rotate((0, 0, 0), (0, 1, 0), 90)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00520699/gpt_generated.stl')
