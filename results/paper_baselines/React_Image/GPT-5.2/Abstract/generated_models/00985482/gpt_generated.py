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
        # --- Parameters (mm) ---
        height = 20.0          # extrusion height (Z)
        outer_bottom = 80.0    # bottom width of outer trapezoid (X direction)
        outer_top = 50.0       # top width of outer trapezoid (X direction)
        outer_trap_h = 50.0    # trapezoid height in sketch (Y direction)
    
        wall = 6.0             # approximate wall thickness around the hole
        hole_scale = 0.78      # alternative shrink factor (used as a safety fallback)
    
        # --- Helper: trapezoid points centered on origin ---
        def trapezoid_points(bottom_w, top_w, trap_h):
            # bottom edge at y = -trap_h/2, top edge at y = +trap_h/2
            yb = -trap_h / 2.0
            yt =  trap_h / 2.0
            return [
                (-bottom_w/2.0, yb),
                ( bottom_w/2.0, yb),
                ( top_w/2.0,    yt),
                (-top_w/2.0,    yt),
            ]
    
        # Outer trapezoid
        outer_pts = trapezoid_points(outer_bottom, outer_top, outer_trap_h)
    
        solid = (
            cq.Workplane("XY")
            .polyline(outer_pts).close()
            .extrude(height)
        )
    
        # Inner (hole) trapezoid: slightly smaller than outer.
        # Reduce widths and height by about 2*wall, but keep positive dimensions.
        hole_bottom = max(outer_bottom - 2*wall, outer_bottom * hole_scale)
        hole_top    = max(outer_top    - 2*wall, outer_top    * hole_scale)
        hole_trap_h = max(outer_trap_h - 2*wall, outer_trap_h * hole_scale)
    
        inner_pts = trapezoid_points(hole_bottom, hole_top, hole_trap_h)
    
        result = (
            solid
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .polyline(inner_pts).close()
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00985482/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00985482/gpt_generated.step')
