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
        page_width = 80    # mm
        page_height = 120  # mm
        page_thickness = 2 # mm
        hole_diameter = 8  # mm
        hole_margin_x = 8  # mm from left edge
        hole_margin_y = 16 # mm from top/bottom edge
    
        # Create the "page" as a thin rectangular solid
        page = (
            cq.Workplane("XY")
            .sketch()
            .rect(page_width, page_height)
            .finalize()
            .extrude(page_thickness)
        )
    
        # Add two holes on the left side (top and bottom)
        # Calculate hole centers
        hole_centers = [
            (-page_width/2 + hole_margin_x,  page_height/2 - hole_margin_y),   # Top left
            (-page_width/2 + hole_margin_x, -page_height/2 + hole_margin_y),   # Bottom left
        ]
    
        result = (
            page
            .faces(">Z").workplane()
            .pushPoints(hole_centers)
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670454/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670454/gpt_generated.step')
