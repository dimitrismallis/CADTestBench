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
        total_w = 160.0      # overall width of the 'h' footprint
        total_h = 90.0       # overall height of the 'h' footprint
        leg_w   = 28.0       # thickness of each vertical leg
        bar_h   = 22.0       # thickness of the middle cross bar (in Y)
        bar_y   = 0.0        # center Y position of the cross bar
        depth_z = 22.0       # extrusion height (bench thickness)
    
        inner_gap_w = total_w - 2 * leg_w
        if inner_gap_w <= 0:
            raise ValueError("Invalid dimensions: leg_w too large vs total_w")
    
        x_left  = -(total_w / 2 - leg_w / 2)
        x_right =  (total_w / 2 - leg_w / 2)
    
        # --- Build solids for each 'h' component, then union ---
        left_leg = (
            cq.Workplane("XY")
            .center(x_left, 0)
            .rect(leg_w, total_h)
            .extrude(depth_z)
        )
    
        right_leg = (
            cq.Workplane("XY")
            .center(x_right, 0)
            .rect(leg_w, total_h)
            .extrude(depth_z)
        )
    
        cross_bar = (
            cq.Workplane("XY")
            .center(0, bar_y)
            .rect(inner_gap_w, bar_h)
            .extrude(depth_z)
        )
    
        bench = left_leg.union(right_leg).union(cross_bar)
    
        # Fillets for nicer bench-like feel
        bench = (
            bench
            .edges("|Z").fillet(2.0)
            .faces(">Z").edges().fillet(1.5)
        )
    
        return bench
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00037135/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00037135/gpt_generated.step')
