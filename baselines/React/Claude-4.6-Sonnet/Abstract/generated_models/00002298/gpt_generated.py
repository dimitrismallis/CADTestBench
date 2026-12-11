import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Base rectangle dimensions
        base_length = 100.0
        base_width = 60.0
        base_height = 5.0  # slight extrusion
    
        # Cut-out dimensions
        cutout_length = 40.0
        cutout_width = 20.0
    
        # The cut-out is positioned at:
        # - midpoint of length (x = 0, since box is centered)
        # - slightly above midpoint of height (y slightly above 0)
        cutout_y_offset = 10.0  # slightly above the midpoint of height (width direction)
    
        # Create the base extruded rectangle (centered at origin)
        base = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # Create the cut-out: positioned at midpoint of length (x=0)
        # and slightly above midpoint of height (y = cutout_y_offset)
        # The cut-out goes all the way through (cutThruAll)
        result = (
            base
            .faces(">Z")
            .workplane()
            .center(0, cutout_y_offset)  # midpoint of length (x=0), slightly above midpoint of width
            .rect(cutout_length, cutout_width)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00002298/gpt_generated.stl')
