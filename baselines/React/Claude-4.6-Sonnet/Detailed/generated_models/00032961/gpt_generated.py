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
        # Dimensions
        total_length = 1.49973
        width = 0.16071
        radius = width / 2  # = 0.080355
        extrusion = 0.05357
        hole_diameter = 0.080357
    
        # The slot2D function creates a stadium shape
        # slot2D(length, diameter, angle) where length is the distance between centers of the semi-circles
        # and diameter is the full width
        # Total length = slot_length + diameter
        # So slot_length (center-to-center) = total_length - width
        slot_length = total_length - width  # = 1.33902
    
        # Create the base plate with stadium shape
        result = (
            cq.Workplane("XY")
            .slot2D(slot_length, width, angle=0)
            .extrude(extrusion)
        )
    
        # Add holes near the center of each semi-circular end
        # The semi-circular ends are centered at ±(slot_length/2) from origin
        # "near the center" means slightly inward from the end
        # Position holes at the center of each semi-circular end
        hole_x = slot_length / 2  # center of each semi-circular end
    
        result = (
            result
            .faces(">Z")
            .workplane()
            .pushPoints([(hole_x, 0), (-hole_x, 0)])
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00032961/gpt_generated.stl')
