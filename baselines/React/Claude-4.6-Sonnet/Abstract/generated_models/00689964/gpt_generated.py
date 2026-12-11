import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        hex_diameter = 20       # Across-flats diameter of hexagon (inscribed circle diameter)
        hex_height = 8          # Height of the hexagonal head
        shaft_diameter = 10     # Diameter of the screw shaft
        shaft_length = 40       # Length of the screw shaft
    
        # Step 1: Create the hexagonal head
        # polygon() in CadQuery takes nSides and diameter (circumscribed circle diameter)
        # For a hex with across-flats = 20mm, circumscribed diameter = 20 / cos(30°)
        hex_circumscribed = hex_diameter / math.cos(math.radians(30))
    
        result = (
            cq.Workplane("XY")
            .polygon(6, hex_circumscribed)   # Regular hexagon
            .extrude(hex_height)             # Extrude upward to form the head
        )
    
        # Step 2: Create the cylindrical shaft
        # The shaft starts at the bottom face of the hex head (Z=0) and goes downward
        result = (
            result
            .faces("<Z")                     # Select the bottom face of the hex head
            .workplane()                     # Set workplane on bottom face
            .circle(shaft_diameter / 2)      # Draw circle for shaft
            .extrude(shaft_length)           # Extrude downward (into negative Z)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00689964/gpt_generated.stl')
