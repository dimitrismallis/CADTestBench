import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        length = 1.5
        width = 0.40625
        height = 0.023438
        hole_diameter = 0.046875
        hole_radius = hole_diameter / 2
    
        # Padding values
        side_padding = 0.048699    # distance from end for single hole
        width_padding = 0.039062   # distance from sides for two holes
        left_padding = 0.242188    # x-offset from right end for hole 2
        right_padding = 0.242228   # x-offset from right end for hole 3
    
        # The box is centered at origin by default
        # X spans: -length/2 to +length/2 = -0.75 to 0.75
        # Y spans: -width/2 to +width/2 = -0.203125 to 0.203125
    
        # Hole positions (in workplane coordinates, relative to box center)
        # Single hole near left end (x = -0.75), centered in width (y = 0)
        x1 = -length / 2 + side_padding   # = -0.75 + 0.048699 = -0.701301
        y1 = 0.0
    
        # Two holes near right end (x = +0.75), symmetric in y
        x2 = length / 2 - left_padding    # = 0.75 - 0.242188 = 0.507812
        y2 = -(width / 2 - width_padding) # = -(0.203125 - 0.039062) = -0.164063
    
        x3 = length / 2 - right_padding   # = 0.75 - 0.242228 = 0.507772
        y3 = +(width / 2 - width_padding) # = +(0.203125 - 0.039062) = +0.164063
    
        # Create the base rectangular box
        result = (
            cq.Workplane("XY")
            .box(length, width, height)
        )
    
        # Cut the three cylindrical holes through the box
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(x1, y1), (x2, y2), (x3, y3)])
            .hole(hole_diameter)
        )
    
        # Translate up by half height so base aligns with Z=0
        result = result.translate((0, 0, height / 2))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00996473/gpt_generated.stl')
