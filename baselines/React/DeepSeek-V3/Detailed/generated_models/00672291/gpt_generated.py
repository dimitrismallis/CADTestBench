import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create L-shaped profile with corrected dimensions
        bracket = (
            cq.Workplane("XY")
            # Start at origin, draw main horizontal part (width will become height when extruded)
            .moveTo(0, 0)
            .hLine(0.015)  # Main body width (will be height after extrusion)
            .vLine(0.75)  # Main length
            .hLine(0.15)  # Top extension width
            .vLine(-0.015)  # Top extension height (matches main body width)
            .hLine(-0.15)  # Back to main body
            .close()  # Complete the profile
            # Extrude to create 3D bracket (0.3 units becomes the height)
            .extrude(0.3)
            # Rotate to make the long side vertical
            .rotate((0,0,0), (1,0,0), 90)
        )
        return bracket
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00672291/gpt_generated.stl')
