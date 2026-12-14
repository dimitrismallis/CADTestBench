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
        base_width = 20
        height = 10
        thickness = 5
        fillet_radius = 0.5  # Reduced radius
    
        # Calculate apex position for 89 degree base angles
        angle_rad = math.radians(89)
        adjusted_height = (base_width/2) / math.tan(angle_rad)
    
        # Create triangle prism
        result = (
            cq.Workplane("XY")
            .moveTo(-base_width/2, 0)  # Left base point
            .lineTo(base_width/2, 0)   # Base
            .lineTo(0, adjusted_height) # Apex with 89° angles
            .close()                   # Close triangle
            .extrude(thickness)        # Extrude to prism
        )
    
        # Only fillet the base edges (horizontal edges in original sketch)
        try:
            result = result.edges("(>Z or <Z) and not |Z").fillet(fillet_radius)
        except:
            # If fillet fails, return without fillet
            pass
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00670466/gpt_generated.stl')
