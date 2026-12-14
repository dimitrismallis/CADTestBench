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
        # Convert meters to mm (CadQuery uses mm by default)
        # Actually, let's keep in meters as CadQuery is unit-agnostic
    
        # Vertical rectangle dimensions
        vert_length = 0.036   # x-direction
        vert_width = 0.0135   # y-direction
        vert_height = 0.9     # z-direction (extrusion)
    
        # Horizontal rectangle dimensions
        horiz_length = 0.24   # x-direction
        horiz_width = 0.0135  # y-direction
        horiz_extrude = 0.036 # z-direction (extrusion)
    
        # Position of horizontal rectangle: 0.15m below top
        # Top is at z = 0.9 (since vertical is centered, top is at z = 0.9/2 = 0.45)
        # Wait - box is centered by default, so vertical goes from -0.45 to +0.45 in Z
        # 0.15m below top means z_start = 0.45 - 0.15 = 0.30
        # The horizontal rectangle is extruded 0.036m, so it goes from z=0.30 to z=0.30+0.036=0.336
        # But let's use centered=False for clarity
    
        # Let's build with centered=False so vertical goes from z=0 to z=0.9
        # Top is at z=0.9, so 0.15m below top = z=0.75
        # Horizontal crossbar starts at z=0.75, extruded 0.036m upward to z=0.786
    
        # Vertical stem: centered in X and Y, from z=0 to z=0.9
        vertical = (
            cq.Workplane("XY")
            .box(vert_length, vert_width, vert_height, centered=(True, True, False))
        )
    
        # Horizontal crossbar: centered in X and Y, starting at z=0.75
        # The crossbar is 0.24m long (x), 0.0135m wide (y), 0.036m tall (z)
        horizontal = (
            cq.Workplane("XY")
            .workplane(offset=0.75)
            .box(horiz_length, horiz_width, horiz_extrude, centered=(True, True, False))
        )
    
        # Combine the two parts
        result = vertical.union(horizontal)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00998300/gpt_generated.stl')
