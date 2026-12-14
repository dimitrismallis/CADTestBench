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
        length = 80.0   # long dimension
        width = 30.0    # short dimension
        height = 10.0   # extrusion height
        fillet_r = 8.0  # fillet radius for the two corners on the top long edge
    
        L = length / 2
        W = width / 2
        r = fillet_r
    
        # Arc midpoints for quarter-circle fillets:
        # Top-right corner: center at (L-r, W-r)
        # Arc from (L, W-r) to (L-r, W), midpoint at (L-r+r/√2, W-r+r/√2)
        tr_mid = (L - r + r / math.sqrt(2), W - r + r / math.sqrt(2))
    
        # Top-left corner: center at (-L+r, W-r)
        # Arc from (-L+r, W) to (-L, W-r), midpoint at (-L+r-r/√2, W-r+r/√2)
        tl_mid = (-L + r - r / math.sqrt(2), W - r + r / math.sqrt(2))
    
        result = (
            cq.Workplane("XY")
            .moveTo(-L, -W)                        # bottom-left corner
            .lineTo(L, -W)                         # bottom long edge →
            .lineTo(L, W - r)                      # right short edge ↑ (stop before fillet)
            .threePointArc(tr_mid, (L - r, W))     # top-right fillet arc
            .lineTo(-L + r, W)                     # top long edge ←
            .threePointArc(tl_mid, (-L, W - r))   # top-left fillet arc
            .lineTo(-L, -W)                        # left short edge ↓
            .close()
            .extrude(height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00997681/gpt_generated.stl')
