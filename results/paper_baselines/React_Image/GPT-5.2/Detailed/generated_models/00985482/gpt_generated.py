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
        # --- Parameters (units as given) ---
        length = 0.75
        width = 0.340821
        height = 0.031444
    
        left_margin = 0.117823
        right_margin = 0.16366
    
        inset = 0.047166  # inward offset for the hole
    
        # Outer trapezoid points (centered about origin)
        xL = -length / 2.0
        xR =  length / 2.0
        yB = -width / 2.0
        yT =  width / 2.0
    
        xTL = xL + left_margin
        xTR = xR - right_margin
        if xTR <= xTL:
            raise ValueError("Margins are too large; top edge length becomes non-positive.")
    
        # --- Build outer solid ---
        outer = (
            cq.Workplane("XY")
            .moveTo(xL, yB)
            .lineTo(xR, yB)
            .lineTo(xTR, yT)
            .lineTo(xTL, yT)
            .close()
            .extrude(height)
        )
    
        # Get the top face outer boundary wire (largest wire)
        top_face_wp = outer.faces(">Z").workplane()
        top_wire = outer.faces(">Z").wires().val()  # should be the outer boundary wire
    
        # --- Cut inner trapezoid ---
        result = (
            top_face_wp
            .add(top_wire)                 # put the wire on the stack
            .toPending()                   # convert stack wire -> pending wire for 2D ops
            .offset2D(-inset, kind="arc")  # inset inward
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00985482/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00985482/gpt_generated.step')
