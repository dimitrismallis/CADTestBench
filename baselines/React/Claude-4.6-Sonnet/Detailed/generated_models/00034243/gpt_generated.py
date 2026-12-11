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
        main_diameter = 1.5
        main_radius = main_diameter / 2  # 0.75
        main_height = 0.1
    
        hole_diameter = 0.1124
        hole_radius = hole_diameter / 2  # 0.0562
    
        padding = 0.041187
    
        # Offset calculation: half main radius - half hole diameter - padding
        offset = (main_radius / 2) - hole_radius - padding
        # offset = 0.375 - 0.0562 - 0.041187 = 0.277613
    
        # Square layout corners at (±offset, ±offset), then rotated 45°
        # After 45° rotation:
        # (offset, offset)   -> (0, offset*sqrt(2))
        # (-offset, offset)  -> (-offset*sqrt(2), 0)
        # (-offset, -offset) -> (0, -offset*sqrt(2))
        # (offset, -offset)  -> (offset*sqrt(2), 0)
    
        d = offset * math.sqrt(2)
    
        hole_positions = [
            (0, d),
            (-d, 0),
            (0, -d),
            (d, 0),
        ]
    
        # Create main cylinder
        result = (
            cq.Workplane("XY")
            .cylinder(main_height, main_radius)
        )
    
        # Add holes on the top face
        result = (
            result
            .faces(">Z")
            .workplane()
            .pushPoints(hole_positions)
            .hole(hole_diameter)
        )
    
        # Rotate entire part 90 degrees around Y-axis
        # Then center it properly
        result = (
            result
            .rotate((0, 0, 0), (0, 1, 0), 90)
        )
    
        # Center the result - after 90° Y rotation, the cylinder axis is now along X
        # The cylinder was centered at origin, so it should still be centered
        # But let's translate to ensure proper centering
        # After rotation around Y by 90°: X->Z, Z->-X, Y->Y
        # The cylinder height was along Z (0.1), now along X
        # Center should remain at origin
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00034243/gpt_generated.stl')
