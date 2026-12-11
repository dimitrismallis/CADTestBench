import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        """
        Create a letter 'R' shape and extrude it.
    
        The R consists of:
        - A vertical stem on the left
        - A D-shaped bowl at the top right (with hollow interior)
        - A diagonal leg extending from the bowl to the bottom right
    
        All dimensions in mm.
        """
    
        # --- Parameters ---
        H = 100.0        # total height
        W = 70.0         # total width
        sw = 15.0        # stem/stroke width
        extrude_d = 20.0 # extrusion depth
    
        # Bowl geometry (occupies top half of the letter)
        bowl_h = H / 2.0          # bowl height span: 50mm
        bowl_r = bowl_h / 2.0     # outer bowl radius: 25mm
        bowl_cx = sw               # bowl center x = right edge of stem
        bowl_cy = H - bowl_r       # bowl center y: 75mm
    
        inner_r = bowl_r - sw      # inner bowl radius: 10mm
    
        # Key outer arc points
        outer_arc_top    = (sw, H)                    # (15, 100)
        outer_arc_right  = (sw + bowl_r, bowl_cy)     # (40, 75)
        outer_arc_bottom = (sw, H - bowl_h)           # (15, 50)
    
        # Key inner arc points
        inner_arc_top    = (sw, bowl_cy + inner_r)    # (15, 85)
        inner_arc_right  = (sw + inner_r, bowl_cy)    # (25, 75)
        inner_arc_bottom = (sw, bowl_cy - inner_r)    # (15, 65)
    
        # Leg diagonal: from bowl bottom (15, 50) to bottom-right (W, 0)
        leg_start = (sw, H - bowl_h)   # (15, 50)
        leg_end   = (W, 0.0)           # (70, 0)
    
        # Compute inward normal for leg thickness
        leg_dx = leg_end[0] - leg_start[0]
        leg_dy = leg_end[1] - leg_start[1]
        leg_len = math.sqrt(leg_dx**2 + leg_dy**2)
        nx = -leg_dy / leg_len   # inward normal x
        ny =  leg_dx / leg_len   # inward normal y
    
        # Inner leg edge points (offset inward by sw)
        leg_inner_start = (leg_start[0] + nx*sw, leg_start[1] + ny*sw)
        leg_inner_end   = (leg_end[0]   + nx*sw, leg_end[1]   + ny*sw)
    
        # -------------------------------------------------------
        # Build the OUTER R profile as a closed 2D wire
        # Path: (0,0) → up left side → top → outer bowl arc → 
        #        leg outer → (W,0) → bottom → back to (0,0)
        # -------------------------------------------------------
        outer_profile = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(0, H)                                    # left side up
            .lineTo(outer_arc_top[0], outer_arc_top[1])      # top of stem
            .threePointArc(outer_arc_right, outer_arc_bottom) # outer bowl arc
            .lineTo(leg_end[0], leg_end[1])                  # diagonal leg
            .lineTo(0, 0)                                    # bottom back
            .close()
        )
    
        # Extrude outer profile
        outer_solid = outer_profile.extrude(extrude_d)
    
        # -------------------------------------------------------
        # Build the INNER bowl cutout (hollow D-shape)
        # Path: inner_arc_top → arc right → arc bottom → line back up
        # -------------------------------------------------------
        inner_profile = (
            cq.Workplane("XY")
            .moveTo(inner_arc_top[0], inner_arc_top[1])
            .threePointArc(inner_arc_right, inner_arc_bottom)
            .lineTo(inner_arc_top[0], inner_arc_top[1])
            .close()
        )
    
        inner_solid = inner_profile.extrude(extrude_d)
    
        # Cut inner bowl from outer shape
        result = outer_solid.cut(inner_solid)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00520638/gpt_generated.stl')
