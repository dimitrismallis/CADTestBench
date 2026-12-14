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
        # Dimensions (units as provided)
        top_L = 1.20302
        top_W = 0.55872
        top_H = 0.020134
    
        leg_S = 0.060403  # square side (length and width)
        leg_H = 0.75
    
        # Tabletop: centered in X/Y, bottom at Z=0
        tabletop = cq.Workplane("XY").box(top_L, top_W, top_H, centered=(True, True, False))
    
        # Leg placement offsets to put legs at corners (inset by half leg size)
        x_off = top_L / 2.0 - leg_S / 2.0
        y_off = top_W / 2.0 - leg_S / 2.0
    
        leg_positions = [
            ( x_off,  y_off),
            ( x_off, -y_off),
            (-x_off,  y_off),
            (-x_off, -y_off),
        ]
    
        # Legs: centered at their placement points, with their top face at Z=0 (so they meet tabletop bottom)
        # Create as boxes with top at Z=0 by placing them from z=-leg_H to z=0
        legs = (
            cq.Workplane("XY", origin=(0, 0, 0))
            .pushPoints(leg_positions)
            .box(leg_S, leg_S, leg_H, centered=(True, True, False))
            .translate((0, 0, -leg_H))
        )
    
        # Union legs with tabletop
        final_result = tabletop.union(legs)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00001817/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00001817/gpt_generated.step')
