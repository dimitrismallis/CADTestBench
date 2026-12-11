import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        length = 0.75       # along Y
        width = 0.21429     # along X
        height = 0.21429    # along Z
    
        hole_diameter = 0.05371
        hole_radius = hole_diameter / 2
        padding = 0.048699  # from edge to hole center
    
        # Hole positions along the length (Y axis)
        # Rectangle centered at origin, so Y ranges from -0.375 to +0.375
        hole_y1 = length / 2 - padding   #  0.326301
        hole_y2 = -(length / 2 - padding)  # -0.326301
    
        # Create the base box
        result = (
            cq.Workplane("XY")
            .box(width, length, height)
            # Select top face and create workplane for holes
            .faces(">Z").workplane()
            # Push hole positions
            .pushPoints([(0, hole_y1), (0, hole_y2)])
            # Cut cylindrical holes through the entire solid
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00033624/gpt_generated.stl')
