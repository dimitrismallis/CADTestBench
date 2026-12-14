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
        # Main plate dimensions
        plate_length = 0.231564   # X
        plate_width  = 0.028954   # Y
        plate_height = 0.926255   # Z
    
        # Smaller rectangle (hole) dimensions
        hole_length = 0.12897     # X
        hole_height = 0.479215    # Z
    
        # Gap from bottom
        gap = 0.005463
    
        # Create the main plate centered at origin
        # Box centered: X from -plate_length/2 to plate_length/2
        #               Y from -plate_width/2 to plate_width/2
        #               Z from -plate_height/2 to plate_height/2
        plate = cq.Workplane("XY").box(plate_length, plate_width, plate_height)
    
        # The plate bottom is at Z = -plate_height/2
        # The hole starts at Z = -plate_height/2 + gap
        # The hole center in Z = -plate_height/2 + gap + hole_height/2
    
        bottom_z = -plate_height / 2
        hole_center_z = bottom_z + gap + hole_height / 2
    
        # The hole is centered in X (at x=0)
        # The hole goes through the full Y width (cut through all)
    
        # Create the cutout by sketching on a workplane at the hole center Z
        # and cutting through in Y direction
        # 
        # Actually, let's sketch on the bottom face and extrude upward as a cut
        # We need to position the rectangle at the correct Z location
        # 
        # Better approach: use a box for the cut shape and subtract it
    
        cut_box = (
            cq.Workplane("XY")
            .box(hole_length, plate_width + 1, hole_height)  # Y oversized to cut through
            .translate((0, 0, hole_center_z))
        )
    
        result = plate.cut(cut_box)
    
        # Translate the entire part
        tx, ty, tz = -0.050509, -0.014477, 0.286873
        result = result.translate((tx, ty, tz))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00684686/gpt_generated.stl')
