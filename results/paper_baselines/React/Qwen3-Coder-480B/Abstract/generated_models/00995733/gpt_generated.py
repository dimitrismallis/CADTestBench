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
        # Create a clean L-shaped object with a curved vertical section
    
        # Define dimensions
        h_length = 25      # Length of horizontal part (smaller)
        h_thickness = 5    # Thickness of horizontal part
        v_thickness = 5    # Thickness of vertical part
        v_height = 60      # Height of vertical part (larger)
    
        # Create the profile using the fluent API
        result = cq.Workplane("XY")
    
        # Draw the L shape with a slight curve in the vertical part
        profile = (result
                   .moveTo(0, 0)
                   .lineTo(h_length, 0)              # Bottom of horizontal part
                   .lineTo(h_length, h_thickness)    # Right side of horizontal part
                   .lineTo(v_thickness, h_thickness) # Connect to vertical part
                   .threePointArc((v_thickness/2, h_thickness + v_height/2),  # Midpoint of arc
                                  (v_thickness, h_thickness + v_height))     # Top of vertical part
                   .lineTo(0, h_thickness + v_height) # Top left
                   .close())                          # Back to start
    
        # Extrude the profile to create a 3D object
        result = profile.extrude(10)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00995733/gpt_generated.stl')
