import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        length = 0.875
        width = 0.15
        height = 1.5
        fillet_r = 0.25
        hole_dia = 0.3
        padding = -0.639071
    
        # Create the base box (rectangle extruded)
        # Rectangle: length=0.875 (X), width=0.15 (Y), height=1.5 (Z)
        result = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(height)
        )
    
        # Fillet the two vertical edges on the +X face (same long edge side)
        # These edges are parallel to Z at x = +length/2
        # The max fillet radius is limited by width/2
        safe_fillet = min(fillet_r, width / 2 - 0.001)  # ~0.074
    
        result = (
            result
            .faces(">X")
            .edges("|Z")
            .fillet(safe_fillet)
        )
    
        # Hole positions:
        # x_hole from center: length/2 + padding = 0.4375 - 0.639071 = -0.201571
        # z_hole positions near top and bottom rounded corners:
        # z_top = height/2 + padding = 0.75 - 0.639071 = 0.110929
        # z_bot = -(height/2 + padding) = -0.110929
        # Note: box is centered, so Z goes from -height/2 to +height/2
    
        x_hole = length / 2 + padding        # -0.201571
        z_hole_top = height / 2 + padding    #  0.110929
        z_hole_bot = -(height / 2 + padding) # -0.110929
    
        # Drill holes through the Y direction (through the width=0.15 dimension)
        # Select the +Y face and place holes at the computed positions
        result = (
            result
            .faces(">Y")
            .workplane()
            .pushPoints([(x_hole, z_hole_top), (x_hole, z_hole_bot)])
            .hole(hole_dia)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00986712/gpt_generated.stl')
