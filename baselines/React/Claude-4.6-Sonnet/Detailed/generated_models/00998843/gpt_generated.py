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
        # Dimensions
        base_length = 0.5   # X direction
        base_width = 0.75   # Y direction
        base_height = 0.15  # Z direction
    
        upper_length = 0.5   # X direction (same)
        upper_width = 0.35   # Y direction (reduced)
        upper_height = 0.15  # Z direction
    
        hole_diameter = 0.2
        hole_radius = hole_diameter / 2
    
        # Build base block centered at origin in XY, sitting on Z=0
        # Base: X from -0.25 to 0.25, Y from -0.375 to 0.375, Z from 0 to 0.15
        base = cq.Workplane("XY").box(base_length, base_width, base_height, centered=(True, True, False))
    
        # Upper block positioned at one end (positive Y end) of the base
        # Upper block Y range: from (0.375 - 0.35) to 0.375 = 0.025 to 0.375
        # Upper block center Y: 0.2
        # Upper block Z range: 0.15 to 0.30
        upper_center_y = (base_width/2 - upper_width/2)  # = 0.375 - 0.175 = 0.2
        upper_center_z = base_height + upper_height/2     # = 0.15 + 0.075 = 0.225
    
        upper = cq.Workplane("XY").box(upper_length, upper_width, upper_height, centered=(True, True, False))
        upper = upper.translate((0, upper_center_y, base_height))
    
        # Combine base and upper
        combined = base.union(upper)
    
        # The hole center in the upper block:
        # X = 0, Y = upper_center_y = 0.2, Z = anywhere (through all)
        # Create hole through the upper block center, passing through both blocks
        hole_center_x = 0
        hole_center_y = upper_center_y  # 0.2
    
        # Select the top face of the upper block and drill hole through all
        combined = (
            combined
            .faces(">Z")
            .workplane()
            .center(hole_center_x, hole_center_y)
            .circle(hole_radius)
            .cutThruAll()
        )
    
        # Now center the entire model at the origin
        # Current bounding box:
        # X: -0.25 to 0.25 → center X = 0
        # Y: -0.375 to 0.375 → center Y = 0
        # Z: 0 to 0.30 → center Z = 0.15
        # Translate by (0, 0, -0.15) to center at origin
    
        bb = combined.val().BoundingBox()
        cx = (bb.xmin + bb.xmax) / 2
        cy = (bb.ymin + bb.ymax) / 2
        cz = (bb.zmin + bb.zmax) / 2
    
        final_result = combined.translate((-cx, -cy, -cz))
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00998843/gpt_generated.stl')
