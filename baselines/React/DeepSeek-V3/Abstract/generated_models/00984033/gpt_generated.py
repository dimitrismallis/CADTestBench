import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Define dimensions
        plate_length = 100  # mm
        plate_width = 50    # mm
        plate_thickness = 5  # mm
        hole_diameter = 8   # mm
    
        # Create base plate with filleted edges
        plate = (cq.Workplane("XY")
                 .box(plate_length, plate_width, plate_thickness)
                 .edges("|Z").fillet(2))  # Add 2mm fillet to vertical edges
    
        # Add three holes in top left quadrant
        hole_spacing = 20  # mm between hole centers
        x_margin = plate_length/4  # 25mm from left edge
        y_margin = plate_width/4   # 12.5mm from top edge
    
        # Calculate hole positions (relative to plate center)
        hole_positions = [
            (-plate_length/2 + x_margin, plate_width/2 - y_margin),  # First hole
            (-plate_length/2 + x_margin + hole_spacing, plate_width/2 - y_margin),  # Second hole
            (-plate_length/2 + x_margin + 2*hole_spacing, plate_width/2 - y_margin)  # Third hole
        ]
    
        # Cut holes through the plate
        plate = plate.faces(">Z").workplane().pushPoints(hole_positions).hole(hole_diameter)
    
        return plate
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00984033/gpt_generated.stl')
