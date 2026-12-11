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
        table_len = 900.0   # X direction
        table_wid = 500.0   # Y direction
        thickness = 30.0    # Z extrusion for both tabletop and legs
    
        leg_height = table_len / 3.0   # approximately 1/3 of table length
        leg_width_y = 80.0             # leg depth in Y
        leg_width_x = 60.0             # leg thickness in X (along table length)
    
        # Place tabletop so its top face is at Z=0 (legs go downward)
        tabletop = cq.Workplane("XY").box(
            table_len, table_wid, thickness, centered=(True, True, False)
        )
    
        # Compute leg centers so they are flush to left/right sides and under the table
        x_left_center = -table_len / 2.0 + leg_width_x / 2.0
        x_right_center = table_len / 2.0 - leg_width_x / 2.0
        y_leg_center = 0.0
    
        # Legs: start at underside of tabletop (Z=0 is table top; underside at Z=-thickness)
        # We model legs as boxes whose top face touches the underside of the tabletop.
        legs = (
            cq.Workplane("XY")
            .pushPoints([(x_left_center, y_leg_center), (x_right_center, y_leg_center)])
            .box(leg_width_x, leg_width_y, leg_height, centered=(True, True, False))
            .translate((0, 0, -thickness))  # move legs down so their top meets tabletop underside
        )
    
        final_result = tabletop.union(legs)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00009307/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00009307/gpt_generated.step')
