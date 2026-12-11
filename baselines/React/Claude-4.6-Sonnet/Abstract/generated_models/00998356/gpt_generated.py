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
        base_width = 60.0
        height = 80.0
        fillet_r = 6.0       # radius for bottom corner fillets
        trunc_y = 68.0       # y-level where top is truncated
        hole_r = 2.0         # radius of small holes
        extrude_h = 8.0      # extrusion height
    
        # Triangle vertices
        # Bottom left: (-30, 0), Bottom right: (30, 0), Top: (0, 80)
        bl = (-base_width/2, 0)
        br = ( base_width/2, 0)
        tp = (0, height)
    
        # --- Compute the truncation line at y = trunc_y ---
        # Left side of triangle goes from bl to tp
        # Parametric: x = bl[0] + t*(tp[0]-bl[0]), y = bl[1] + t*(tp[1]-bl[1])
        # At y = trunc_y: t = (trunc_y - bl[1]) / (tp[1] - bl[1])
        t_left = (trunc_y - bl[1]) / (tp[1] - bl[1])
        trunc_left = (bl[0] + t_left*(tp[0]-bl[0]), trunc_y)
    
        t_right = (trunc_y - br[1]) / (tp[1] - br[1])
        trunc_right = (br[0] + t_right*(tp[0]-br[0]), trunc_y)
    
        # --- Compute fillet tangent points for bottom corners ---
        # Bottom left corner: edges go right (to br) and up-right (to tp)
        # We need unit vectors along each edge from the corner
    
        # Bottom left corner (-30, 0):
        # Edge 1: along bottom to right -> direction (1, 0)
        # Edge 2: along left side up -> direction toward tp from bl
        def unit(v):
            l = math.sqrt(v[0]**2 + v[1]**2)
            return (v[0]/l, v[1]/l)
    
        # BL corner
        bl_e1 = unit((br[0]-bl[0], br[1]-bl[1]))  # along bottom edge rightward
        bl_e2 = unit((tp[0]-bl[0], tp[1]-bl[1]))  # along left side upward
    
        # BR corner
        br_e1 = unit((bl[0]-br[0], bl[1]-br[1]))  # along bottom edge leftward
        br_e2 = unit((tp[0]-br[0], tp[1]-br[1]))  # along right side upward
    
        # Tangent points for fillet at BL:
        bl_t1 = (bl[0] + fillet_r * bl_e1[0], bl[1] + fillet_r * bl_e1[1])
        bl_t2 = (bl[0] + fillet_r * bl_e2[0], bl[1] + fillet_r * bl_e2[1])
    
        # Tangent points for fillet at BR:
        br_t1 = (br[0] + fillet_r * br_e1[0], br[1] + fillet_r * br_e1[1])
        br_t2 = (br[0] + fillet_r * br_e2[0], br[1] + fillet_r * br_e2[1])
    
        # Now build the profile wire:
        # Start at bl_t1 (on bottom edge, just right of BL corner)
        # Go right along bottom to br_t1
        # Arc around BR corner from br_t1 to br_t2
        # Go up-left along right side to trunc_right
        # Go left along truncation line to trunc_left
        # Go down-right along left side to bl_t2
        # Arc around BL corner from bl_t2 to bl_t1
        # Close
    
        # For the arc, we need a midpoint on the arc (the corner point itself is NOT on the arc)
        # The arc passes through the tangent points and curves around the corner
        # We can use threePointArc with the corner as the middle point approximation
        # Actually, for a proper fillet arc, the midpoint of the arc is at:
        # corner + fillet_r * bisector_unit
        # where bisector points away from the corner (inward to the shape)
    
        def bisector_inward(e1, e2):
            # e1, e2 are unit vectors pointing AWAY from corner along edges
            # bisector points inward (into the shape)
            b = (e1[0]+e2[0], e1[1]+e2[1])
            return unit(b)
    
        bl_bis = bisector_inward(bl_e1, bl_e2)
        br_bis = bisector_inward(br_e1, br_e2)
    
        # Arc midpoint (on the arc, at the bisector direction from corner)
        # The center of the fillet circle is at corner + fillet_r/sin(half_angle) * bisector
        # But for threePointArc we just need a point ON the arc
        # The midpoint of the arc is at: corner + fillet_r * (bisector / |bisector| * something)
        # Actually: arc_mid = corner + fillet_r * bisector_unit (this is approximately right for small angles)
        # More precisely: the arc midpoint is at distance fillet_r from center, 
        # center is at corner + d*bisector where d = fillet_r/sin(half_angle)
    
        def half_angle(e1, e2):
            cos_a = e1[0]*e2[0] + e1[1]*e2[1]
            cos_a = max(-1, min(1, cos_a))
            angle = math.acos(cos_a)
            return angle / 2
    
        def arc_midpoint(corner, e1, e2, r):
            ha = half_angle(e1, e2)
            bis = bisector_inward(e1, e2)
            d = r / math.sin(ha)  # distance from corner to circle center
            center = (corner[0] + d*bis[0], corner[1] + d*bis[1])
            # midpoint of arc is at center - r*bis (pointing back toward corner direction)
            # Actually arc midpoint is at center + r * (-bis) direction... 
            # The arc midpoint is the point on the circle closest to the corner
            # which is center - r * (center-corner)/|center-corner| * ... 
            # = center - r * bis (since bis points from corner to center)
            arc_mid = (center[0] - r*bis[0], center[1] - r*bis[1])
            return arc_mid
    
        bl_arc_mid = arc_midpoint(bl, bl_e1, bl_e2, fillet_r)
        br_arc_mid = arc_midpoint(br, br_e1, br_e2, fillet_r)
    
        # Build the 2D profile using CadQuery Workplane wire drawing
        profile = (
            cq.Workplane("XY")
            .moveTo(bl_t1[0], bl_t1[1])
            .lineTo(br_t1[0], br_t1[1])
            .threePointArc((br_arc_mid[0], br_arc_mid[1]), (br_t2[0], br_t2[1]))
            .lineTo(trunc_right[0], trunc_right[1])
            .lineTo(trunc_left[0], trunc_left[1])
            .lineTo(bl_t2[0], bl_t2[1])
            .threePointArc((bl_arc_mid[0], bl_arc_mid[1]), (bl_t1[0], bl_t1[1]))
            .close()
        )
    
        # Extrude the profile
        solid = profile.extrude(extrude_h)
    
        # Now add holes near each corner region
        # Near BL corner: center of fillet arc region
        # Near BR corner: center of fillet arc region  
        # Near truncated top: midpoint of truncation edge
    
        # Hole positions (on top face, relative to XY)
        # BL hole: slightly inward from BL corner
        bl_hole = (bl[0] + 10, bl[1] + 8)
        br_hole = (br[0] - 10, br[1] + 8)
        # Top truncated edge midpoint
        top_mid = ((trunc_left[0] + trunc_right[0])/2, (trunc_left[1] + trunc_right[1])/2)
        top_hole = (top_mid[0], top_mid[1] - 8)
    
        # Cut holes through the solid
        solid = (
            solid
            .faces(">Z").workplane()
            .pushPoints([bl_hole, br_hole, top_hole])
            .hole(hole_r * 2)  # hole takes diameter
        )
    
        return solid
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00998356/gpt_generated.stl')
