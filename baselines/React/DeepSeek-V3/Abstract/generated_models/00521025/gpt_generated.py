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
        # Base rectangle dimensions
        base_width = 100
        base_height = 50
        base_thickness = 10
    
        # Create base rectangle with extrusion
        result = cq.Workplane("XY").box(base_width, base_height, base_thickness)
    
        # Calculate hole dimensions (1/8th of base)
        hole_width = base_width / 8
        hole_height = base_height / 8
    
        # Position hole closer to bottom (1/5 from bottom edge)
        y_offset = -base_height/2 + base_height/5
    
        # Create and cut the hole with filleted edges
        result = (result
                  .faces(">Z")  # Select top face
                  .workplane()  # Create workplane on top face
                  .transformed(offset=(0, y_offset, 0))  # Move to hole position
                  .rect(hole_width, hole_height)  # Create hole profile
                  .cutThruAll()  # Cut through entire thickness
                  .edges("|Z")  # Select vertical edges of hole
                  .fillet(1)  # Add small fillet to hole edges
                 )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00521025/gpt_generated.stl')
