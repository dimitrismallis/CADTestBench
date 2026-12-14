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
        # Parameters
        plate_length = 100.0
        plate_width = 20.0
        plate_thickness = 5.0
        hole_diameter = 6.0
        hole_inset = 15.0  # Distance from end to hole center
    
        # Create the 2D profile using fluent API
        # Draw a rectangle with semicircular ends
        profile = (
            cq.Workplane("XY")
            .moveTo(-plate_length/2 + plate_width/2, -plate_width/2)  # Start at left bottom
            .hLine(plate_length - plate_width)  # Horizontal line along bottom
            .threePointArc((plate_length/2, 0), (plate_length/2 - plate_width/2, plate_width/2))  # Right semicircle
            .hLine(-(plate_length - plate_width))  # Horizontal line along top
            .threePointArc((-plate_length/2, 0), (-plate_length/2 + plate_width/2, -plate_width/2))  # Left semicircle
            .close()  # Close the wire
        )
    
        # Extrude the profile to create the 3D plate
        plate = profile.extrude(plate_thickness)
    
        # Add holes near each end
        result = (
            plate
            .faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .pushPoints([(-plate_length/2 + hole_inset, 0), (plate_length/2 - hole_inset, 0)])  # Points for hole centers
            .hole(hole_diameter)  # Create holes
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00032961/gpt_generated.stl')
