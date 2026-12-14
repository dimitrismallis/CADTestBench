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
        # ---- Parameters (mm) ----
        depth = 40.0               # extrusion depth (+Z)
        total_width = 80.0         # overall width (X)
        total_height = 50.0        # overall height (Y)
    
        top_thickness = 8.0
        leg_width = 2.0 * top_thickness  # upright columns twice the width of horizontal section
    
        hole_d = 8.0
    
        # Derived inner opening dimensions (between legs, under the top beam)
        inner_width = total_width - 2.0 * leg_width
        inner_height = total_height - top_thickness
    
        if inner_width <= 0 or inner_height <= 0:
            raise ValueError("Invalid parameters: inner opening must be positive.")
    
        # Coordinates for U outline (single closed wire)
        x0 = -total_width / 2.0
        x1 = x0 + leg_width
        x2 = -x1
        x3 = -x0
    
        y0 = -total_height / 2.0
        y3 = total_height / 2.0
        y2 = y3 - top_thickness  # underside of top beam
    
        # ---- Build inverted-table solid by extruding a U-shaped closed profile ----
        solid = (
            cq.Workplane("XY")
            .moveTo(x0, y0)
            .lineTo(x0, y3)
            .lineTo(x3, y3)
            .lineTo(x3, y0)
            .lineTo(x2, y0)
            .lineTo(x2, y2)
            .lineTo(x1, y2)
            .lineTo(x1, y0)
            .close()
            .extrude(depth)
        )
    
        # ---- Hole through the horizontal surface (top face, normal +Y) ----
        # Drill through the top beam thickness; set depth slightly larger than thickness to ensure cut.
        result = (
            solid
            .faces("+Y").workplane(centerOption="CenterOfMass")
            .hole(hole_d, depth=top_thickness + 1.0)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00996001/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00996001/gpt_generated.step')
