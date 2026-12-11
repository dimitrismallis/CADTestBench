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
        # --- Parameters ---
        n_points = 5
        r_outer = 30.0
        r_inner = 13.0
        height = 10.0
    
        # Jitter angles (degrees) applied to each of the 10 vertices (outer/inner alternating)
        # Non-uniform so "each vertice should create a slightly different angle".
        base_step = 360.0 / (n_points * 2)  # 36 deg for 5-point star (10 vertices)
        jitter_deg = [0.0, 1.8, -1.2, 2.6, -2.1, 1.1, -2.8, 2.0, -1.5, 0.9]
    
        # Build list of star vertices (10 points), starting at 90° (pointing up)
        pts = []
        start_deg = 90.0
        for i in range(n_points * 2):
            r = r_outer if i % 2 == 0 else r_inner
            a = math.radians(start_deg + i * base_step + jitter_deg[i])
            pts.append((r * math.cos(a), r * math.sin(a)))
    
        # Create a closed wire from the points, then extrude
        wp = cq.Workplane("XY").moveTo(pts[0][0], pts[0][1])
        for x, y in pts[1:]:
            wp = wp.lineTo(x, y)
        wp = wp.close()
    
        result = wp.extrude(height)
    
        # Optional: small fillet to make edges less sharp (comment out if not desired)
        # result = result.edges("|Z").fillet(0.6)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00681589/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00681589/gpt_generated.step')
