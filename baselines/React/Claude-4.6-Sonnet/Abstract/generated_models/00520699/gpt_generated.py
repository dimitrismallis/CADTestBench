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
        bulb_radius = 4.0       # radius of the circular bulb
        bulb_extrude = 3.0      # extrusion height of the bulb
    
        stem_width = 3.0        # width of the rectangular stem
        stem_height = 45.0      # length of the stem (very long)
        stem_extrude = 2.0      # extrusion height of the stem (slightly less than bulb)
    
        # The stem sits on top of the bulb circle
        # Bulb is centered at origin, so top of bulb circle is at y = bulb_radius
        # Stem rectangle center y = bulb_radius + stem_height/2
        stem_center_y = bulb_radius + stem_height / 2.0
    
        # Create the bulb (circle extruded)
        bulb = (
            cq.Workplane("XY")
            .circle(bulb_radius)
            .extrude(bulb_extrude)
        )
    
        # Create the stem (rectangle extruded, positioned above the bulb)
        stem = (
            cq.Workplane("XY")
            .center(0, stem_center_y)
            .rect(stem_width, stem_height)
            .extrude(stem_extrude)
        )
    
        # Union the two parts
        result = bulb.union(stem)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00520699/gpt_generated.stl')
