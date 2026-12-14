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
        # Parameters (mm)
        page_w = 80.0      # width in X
        page_h = 120.0     # height in Y
        thickness = 2.0    # small extrusion in Z
    
        hole_d = 6.0
        hole_x_from_left = 10.0   # distance from left edge to hole center
        hole_y_margin = 20.0      # distance from top/bottom edge to hole center
    
        # Base "page"
        page = (
            cq.Workplane("XY")
            .rect(page_w, page_h)
            .extrude(thickness)
        )
    
        # Hole locations in the top face workplane (XY coordinates)
        x_hole = -page_w / 2 + hole_x_from_left
        y_top = page_h / 2 - hole_y_margin
        y_bottom = -page_h / 2 + hole_y_margin
    
        result = (
            page
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(x_hole, y_top), (x_hole, y_bottom)])
            .hole(hole_d)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670454/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670454/gpt_generated.step')
