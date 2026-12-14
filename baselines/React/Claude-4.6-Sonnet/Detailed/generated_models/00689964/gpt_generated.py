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
        hex_side = 0.61859          # side length of hexagon
        hex_height = 0.214286       # extrusion height of hexagonal head
        bolt_diameter = 0.321427    # diameter of the bolt shaft
        bolt_height = 0.75025       # extrusion height of bolt shaft
    
        # Step 1: Create the hexagonal head
        # A regular hexagon with side length s has an inscribed circle radius (apothem) = s * sqrt(3)/2
        # CadQuery's polygon uses the diameter of the circumscribed circle (vertex-to-vertex)
        # For a regular hexagon, circumradius = side length
        hex_circumdiameter = hex_side * 2  # diameter of circumscribed circle
    
        result = (
            cq.Workplane("XY")
            .polygon(6, hex_circumdiameter)   # regular hexagon, diameter = 2 * side length
            .extrude(hex_height)
        )
    
        # Step 2: Create the bolt shaft (circle extruded upward from top of hex head)
        result = (
            result
            .faces(">Z")
            .workplane()
            .circle(bolt_diameter / 2)
            .extrude(bolt_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00689964/gpt_generated.stl')
