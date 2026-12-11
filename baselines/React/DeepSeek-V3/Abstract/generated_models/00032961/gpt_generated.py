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
        length = 100  # total length of brace
        width = 20    # width of brace
        thickness = 3 # thickness of brace
        hole_dia = 5  # hole diameter
        hole_offset = 8  # distance from end to hole center
    
        # Create proper stadium shape (rectangle with semicircular ends)
        half_length = (length - width)/2
        profile = (
            cq.Workplane("XY")
            .moveTo(-half_length, -width/2)
            .hLine(width, forConstruction=True)  # Construction line for arc center
            .tangentArcPoint((0, width))
            .hLine(length - width)
            .tangentArcPoint((0, -width))
            .hLine(-(length - width))
            .close()
        )
    
        # Extrude to create 3D object and add fillets
        brace = (
            profile.extrude(thickness)
            .edges("|Z")
            .fillet(1)  # Smooth the vertical edges
        )
    
        # Add holes centered in the semicircular ends
        brace = (
            brace.faces(">Z")
            .workplane()
            .moveTo(-(length/2 - hole_offset), 0)
            .hole(hole_dia)
            .moveTo(length/2 - hole_offset, 0)
            .hole(hole_dia)
        )
    
        return brace
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00032961/gpt_generated.stl')
