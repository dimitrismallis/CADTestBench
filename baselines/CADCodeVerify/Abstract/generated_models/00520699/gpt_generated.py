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
        bulb_radius = 6
        bulb_height = 5
        stem_width = 4
        stem_length = 50
        stem_height = 4  # slightly less than bulb_height
    
        # Create the bulb (circle extruded)
        bulb = (
            cq.Workplane("XY")
            .circle(bulb_radius)
            .extrude(bulb_height)
        )
    
        # Create the stem (rectangle extruded), positioned so its bottom touches the top of the bulb
        stem = (
            cq.Workplane("XY")
            .center(0, bulb_radius)  # move up so bottom edge aligns with bulb top
            .rect(stem_width, stem_length)
            .extrude(stem_height)
            .translate((0, 0, bulb_height - stem_height))  # align stem top with bulb top
        )
    
        # Combine bulb and stem
        thermometer = bulb.union(stem)
    
        return thermometer
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00520699/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00520699/gpt_generated.step')
