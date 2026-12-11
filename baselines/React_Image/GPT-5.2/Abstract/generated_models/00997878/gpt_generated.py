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
        # --- Parameters (mm) ---
        H = 60.0
        W = 2.0 * H
        D = H / 4.0
    
        hole_w = (5.0 / 12.0) * W
        hole_h = (7.0 / 10.0) * H
        hole_r = 0.12 * min(hole_w, hole_h)
    
        web_mid = 0.08 * W
        x_off = (web_mid / 2.0) + (hole_w / 2.0)
    
        # --- Base block ---
        block = cq.Workplane("XY").rect(W, H).extrude(D)
    
        # --- Cutters for the two holes ---
        # Extrude upward then shift down so it protrudes below the block for a clean cut.
        cutter = (
            cq.Workplane("XY")
            .pushPoints([(-x_off, 0.0), (x_off, 0.0)])
            .rect(hole_w, hole_h)
            .extrude(D + 2.0)
            .translate((0, 0, -1.0))
        )
    
        result = block.cut(cutter)
    
        # --- Round the hole corners by filleting the inner vertical edges ---
        # Use an edge filter that targets vertical edges near the hole centers to avoid filleting outer edges.
        # We'll select all vertical edges, then keep those whose X coordinate magnitude is near x_off.
        def is_hole_edge(e):
            c = e.Center()
            return (abs(abs(c.x) - x_off) < (hole_w * 0.6)) and (abs(c.y) < (hole_h * 0.6))
    
        hole_edges = result.edges("|Z").filter(is_hole_edge)
        result = hole_edges.fillet(hole_r)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997878/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997878/gpt_generated.step')
