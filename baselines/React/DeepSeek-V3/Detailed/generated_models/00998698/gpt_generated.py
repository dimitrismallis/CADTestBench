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
        # Create and extrude base rectangle first
        base = cq.Workplane("XY").rect(0.5, 0.433013).extrude(0.125)
    
        # Calculate triangle cut positions (right triangles with legs of 0.05 units)
        triangle_size = 0.05
        half_length = 0.25
        half_width = 0.2165065
    
        # Create workplanes at each corner and cut triangles
        octagon = (
            base.faces(">Z").workplane()
            .moveTo(half_length, half_width).polygon(3, triangle_size * math.sqrt(2)).cutBlind(-0.125)
            .faces(">Z").workplane()
            .moveTo(-half_length, half_width).polygon(3, triangle_size * math.sqrt(2)).cutBlind(-0.125)
            .faces(">Z").workplane()
            .moveTo(-half_length, -half_width).polygon(3, triangle_size * math.sqrt(2)).cutBlind(-0.125)
            .faces(">Z").workplane()
            .moveTo(half_length, -half_width).polygon(3, triangle_size * math.sqrt(2)).cutBlind(-0.125)
        )
    
        # Calculate exact hexagon positions at ends of octagon
        hex_offset = half_length - 0.125  # Position at ends accounting for hexagon radius
    
        # Create first hexagon leg
        hex1 = (
            octagon.faces(">Z").workplane(centerOption="CenterOfMass")
            .transformed(offset=(hex_offset, 0, 0))
            .polygon(6, 0.25)
            .extrude(0.75)
        )
    
        # Create second hexagon leg
        hex2 = (
            octagon.faces(">Z").workplane(centerOption="CenterOfMass")
            .transformed(offset=(-hex_offset, 0, 0))
            .polygon(6, 0.25)
            .extrude(0.75)
        )
    
        # Combine all parts
        return hex1.add(hex2)
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00998698/gpt_generated.stl')
