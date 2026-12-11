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
        # Main prism dimensions
        prism_length = 1.0    # X
        prism_width  = 0.1    # Y
        prism_height = 1.25   # Z
    
        # Hole dimensions
        hole_length = 0.5     # X
        hole_width  = 0.1     # Y (matches prism width - goes through)
        hole_height = 0.075   # Z
    
        # Bottom padding from base of prism
        bottom_padding = 0.25
    
        # Create the main prism (centered at origin)
        prism = cq.Workplane("XY").box(prism_length, prism_width, prism_height)
    
        # Calculate hole center Z position
        # Prism base is at Z = -prism_height/2 = -0.625
        prism_base_z = -prism_height / 2
        hole_bottom_z = prism_base_z + bottom_padding
        hole_center_z = hole_bottom_z + hole_height / 2
        # hole_center_z = -0.625 + 0.25 + 0.0375 = -0.3375
    
        # Create the hole as a box to cut
        hole = cq.Workplane("XY").box(hole_length, hole_width + 0.01, hole_height)
        # Move hole to correct Z position (it's centered at 0 by default, move to hole_center_z)
        hole = hole.translate((0, 0, hole_center_z))
    
        # Cut the hole from the prism
        result = prism.cut(hole)
    
        # Translate slightly for better positioning and visualization
        result = result.translate((0, 0, prism_height / 2))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00521025/gpt_generated.stl')
