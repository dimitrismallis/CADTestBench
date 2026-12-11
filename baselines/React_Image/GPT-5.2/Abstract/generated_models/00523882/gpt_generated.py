import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_right_trapezoid_wire(wp: cq.Workplane, h: float, b_bot: float, b_top: float) -> cq.Workplane:
        """
        Creates a closed right-trapezoid profile centered vertically about the workplane origin.
        Right trapezoid: left side vertical, bottom and top horizontal, right side slanted.
        Coordinates in the workplane's 2D (x,y).
        """
        y0 = -h / 2
        y1 =  h / 2
    
        # Left side at x = 0, right side slopes as base changes with y
        pts = [
            (0.0, y0),            # bottom-left
            (b_bot, y0),          # bottom-right
            (b_top, y1),          # top-right (shifted left/right depending on b_top)
            (0.0, y1),            # top-left
        ]
        return wp.polyline(pts).close()
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        # Main trapezoid (taller extrusion)
        h1 = 30.0
        b1_bot = 60.0
        b1_top = 35.0
        extrude1 = 25.0
    
        # Side trapezoid (slightly larger profile, much shorter extrusion)
        scale = 1.10
        h2 = h1 * scale
        b2_bot = b1_bot * scale
        b2_top = b1_top * scale
        extrude2 = 6.0
    
        # --- Main solid ---
        main = (
            cq.Workplane("XY")
            .center(-b1_bot/2, 0)  # center the trapezoid roughly around X=0
        )
        main = create_right_trapezoid_wire(main, h=h1, b_bot=b1_bot, b_top=b1_top).extrude(extrude1)
    
        # --- Attached side solid on one side (right face) ---
        # Create a workplane on the +X face and sketch the second trapezoid there.
        # On the X face, the sketch plane is YZ; we draw in (y,z) of that plane.
        # We'll center it about the face center for clean attachment.
        side = (
            main
            .faces(">X").workplane(centerOption="CenterOfMass")
            .center(0, 0)
        )
        side = create_right_trapezoid_wire(side, h=h2, b_bot=b2_bot, b_top=b2_top).extrude(extrude2)
    
        return side
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00523882/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00523882/gpt_generated.step')
