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
        base_len = 80.0   # X size
        base_wid = 50.0   # Y size
        base_h   = 12.0   # Z height
    
        l_outer_x = 35.0  # overall X span of L footprint
        l_outer_y = 30.0  # overall Y span of L footprint
        l_thk     = 10.0  # leg thickness (both legs)
        l_h       = 25.0  # height of L block above base
    
        # --- Base block: sketch rectangle then extrude ---
        base = (
            cq.Workplane("XY")
            .rect(base_len, base_wid)
            .extrude(base_h)
        )
    
        # L-shape profile defined in local coords with outer corner at (0,0)
        # and extending into -X and -Y so we can align that outer corner to a base corner.
        # Polygon points (counter-clockwise):
        # (0,0) -> (-outer_x,0) -> (-outer_x,-thk) -> (-thk,-thk)
        # -> (-thk,-outer_y) -> (0,-outer_y) -> close
        l_pts = [
            (0.0, 0.0),
            (-l_outer_x, 0.0),
            (-l_outer_x, -l_thk),
            (-l_thk, -l_thk),
            (-l_thk, -l_outer_y),
            (0.0, -l_outer_y),
        ]
    
        # --- L block: on top face, align outer corner with base corner, then extrude ---
        l_block = (
            base
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            # move workplane origin to the top-front-right corner of the base
            .center(base_len / 2.0, base_wid / 2.0)
            .polyline(l_pts)
            .close()
            .extrude(l_h)
        )
    
        return l_block
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998012/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998012/gpt_generated.step')
