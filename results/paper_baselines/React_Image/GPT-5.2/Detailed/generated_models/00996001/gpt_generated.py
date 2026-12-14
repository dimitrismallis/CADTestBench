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
        # --- Given dimensions ---
        top_thk = 0.083333          # thickness of horizontal section (top web)
        col_w   = 0.416667          # width of each upright column
        height  = 0.475             # extrusion height (Z)
        hole_d  = 0.1375            # hole diameter
    
        # Not specified: overall span / opening; pick a reasonable param
        inner_gap = 1.0             # clear opening between columns (X direction)
    
        # Overall outer dimensions of the U profile in the sketch plane
        outer_x = inner_gap + 2 * col_w
        outer_y = col_w + top_thk   # total depth: column depth + top web thickness
    
        # Inner void dimensions (opens downward): remove everything except top web
        inner_x = inner_gap
        inner_y = col_w             # leave top_thk at the "top" (positive Y)
    
        # Start with full outer block extruded, then cut the inner void from the bottom side
        body = cq.Workplane("XY").rect(outer_x, outer_y).extrude(height)
    
        # Cut a pocket that opens to the underside of the "table":
        # Place the cut rectangle centered in X and shifted in Y so it touches the bottom outer edge.
        # Outer y spans [-outer_y/2, +outer_y/2]; inner cut spans [-outer_y/2, -outer_y/2+inner_y]
        cut_center_y = -outer_y / 2 + inner_y / 2
    
        body = (
            body.faces(">Z").workplane()
            .center(0, cut_center_y)
            .rect(inner_x, inner_y)
            .cutThruAll()
        )
    
        # Hole at center of the top horizontal surface (top face), drilled through
        body = body.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        return body
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00996001/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00996001/gpt_generated.step')
