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
        # Dimensions (interpreting "units" as mm-equivalent modeling units)
        table_L = 1.5
        table_W = 0.32143
        table_H = 0.064286
    
        leg_L = 0.064286   # along X
        leg_W = 0.32143    # along Y
        leg_H = 0.47129    # along Z
    
        # Place tabletop so its top is at Z=table_H, bottom at Z=0
        tabletop = cq.Workplane("XY").box(table_L, table_W, table_H, centered=(True, True, False))
    
        # Leg X positions: about 1/3 of table length from respective ends
        # End positions are at ±table_L/2, so "1/3 from the end" => inset = table_L/3
        inset = table_L / 3.0
        x_left_center = -table_L / 2.0 + inset
        x_right_center = table_L / 2.0 - inset
    
        # Legs: top face meets underside of tabletop at Z=0, so legs extend downward to -leg_H
        # Build legs centered in X/Y, but from Z=-leg_H to Z=0 via centered=(..., ..., False) and translation.
        leg = cq.Workplane("XY").box(leg_L, leg_W, leg_H, centered=(True, True, False)).translate((0, 0, -leg_H))
    
        left_leg = leg.translate((x_left_center, 0, 0))
        right_leg = leg.translate((x_right_center, 0, 0))
    
        # Combine
        result = tabletop.union(left_leg).union(right_leg)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00009307/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00009307/gpt_generated.step')
