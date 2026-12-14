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
        length = 0.058594   # shorter dimension
        width = 0.75        # longer dimension
        height = 0.216797   # extrusion height
    
        # Fillet radius
        fillet_radius = height - 0.1875  # = 0.029297
    
        w = width    # 0.75
        l = length   # 0.058594
        r = fillet_radius  # 0.029297
    
        # Build the profile with filleted top two corners
        # Starting from bottom-left, going clockwise:
        # Bottom edge (straight)
        # Right edge (straight, stopping before top-right corner)
        # Top-right fillet arc
        # Top edge (straight)
        # Top-left fillet arc
        # Left edge (straight back to start)
    
        # Note: radiusArc(endpoint, radius) - positive radius = clockwise arc
        # We're drawing clockwise, so fillets at top corners need positive radius
    
        profile = (
            cq.Workplane("XY")
            .moveTo(-w/2, -l/2)
            .lineTo(w/2, -l/2)
            .lineTo(w/2, l/2 - r)
            .radiusArc((w/2 - r, l/2), -r)
            .lineTo(-w/2 + r, l/2)
            .radiusArc((-w/2, l/2 - r), -r)
            .lineTo(-w/2, -l/2)
            .close()
            .extrude(height)
        )
    
        return profile
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00997681/gpt_generated.stl')
