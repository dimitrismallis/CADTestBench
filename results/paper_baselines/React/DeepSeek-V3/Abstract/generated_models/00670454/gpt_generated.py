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
        # Create a rectangular plate (like a sheet of paper)
        plate_length = 210  # mm (A4 width)
        plate_width = 297   # mm (A4 height)
        plate_thickness = 0.1  # mm (paper thin)
    
        # Create the base plate with rounded corners
        plate = (
            cq.Workplane("XY")
            .rect(plate_length, plate_width)
            .extrude(plate_thickness)
            .edges("|Z")
            .fillet(2)  # Small radius for paper corners
        )
    
        # Add hole-punch holes on the left side
        hole_diameter = 6  # mm
        hole_margin = 12   # mm from edges
        csk_angle = 45     # degrees (countersink angle)
        csk_diameter = 10  # mm
    
        # Calculate hole positions (left side, top and bottom)
        top_hole_pos = (-plate_length/2 + hole_margin, plate_width/2 - hole_margin)
        bottom_hole_pos = (-plate_length/2 + hole_margin, -plate_width/2 + hole_margin)
    
        # Add the countersunk holes
        plate = (
            plate.faces(">Z")  # Select top face
            .workplane()       # Create workplane on top face
            .pushPoints([top_hole_pos, bottom_hole_pos])  # Positions for holes
            .cskHole(hole_diameter, csk_diameter, csk_angle)  # Countersunk holes
        )
    
        return plate
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00670454/gpt_generated.stl')
