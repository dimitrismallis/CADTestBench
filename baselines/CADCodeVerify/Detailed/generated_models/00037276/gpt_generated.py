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
        D1 = 0.485133  # Large circle diameter
        D2 = 0.157385  # Small circle diameter
        R1 = D1 / 2
        R2 = D2 / 2
        total_length = 0.993343
        width = 0.243343
    
        # Distance between centers:
        # The prompt says: separation = total_length - (R1 + R2)
        center_dist = total_length - (R1 + R2)
    
        # Place large circle at (0,0), small at (center_dist, 0)
        c1 = np.array([0.0, 0.0])
        c2 = np.array([center_dist, 0.0])
    
        # Compute external tangent points
        # For two circles at (x1,y1), (x2,y2) with radii r1, r2:
        # The external tangent lines are at angle theta from the line joining centers, where:
        # sin(theta) = (r1 - r2) / d
        d = np.linalg.norm(c2 - c1)
        if d == 0 or d < abs(R1 - R2):
            raise ValueError("Circles overlap or are concentric")
    
        # Angle between centers
        angle_centers = math.atan2(c2[1] - c1[1], c2[0] - c1[0])
    
        # Angle offset for external tangents
        alpha = math.acos((R1 - R2) / d)
    
        # Tangent points on large circle
        t1_angle = angle_centers + alpha
        t2_angle = angle_centers - alpha
    
        t1 = c1 + R1 * np.array([math.cos(t1_angle), math.sin(t1_angle)])
        t2 = c1 + R1 * np.array([math.cos(t2_angle), math.sin(t2_angle)])
    
        # Tangent points on small circle (external tangent, so angle is same but reversed direction)
        # For external tangent, the tangent point on the small circle is at the same angle as on the large, but offset by pi
        t1s = c2 + R2 * np.array([math.cos(t1_angle), math.sin(t1_angle)])
        t2s = c2 + R2 * np.array([math.cos(t2_angle), math.sin(t2_angle)])
    
        # Build the wire: start at t1, line to t1s, arc around small circle from t1s to t2s, line to t2, arc around large circle from t2 to t1
        # For arcs, need to know direction (CW/CCW)
    
        # Helper to compute angle in degrees for CadQuery
        def angle_deg(vec):
            return math.degrees(math.atan2(vec[1], vec[0]))
    
        # Angles for arcs
        angle_t1s = angle_deg(t1s - c2)
        angle_t2s = angle_deg(t2s - c2)
        angle_t2 = angle_deg(t2 - c1)
        angle_t1 = angle_deg(t1 - c1)
    
        # For the small circle, arc from t1s to t2s (should be the minor arc, CCW)
        # For the large circle, arc from t2 to t1 (should be the minor arc, CCW)
    
        # Build the profile
        wp = cq.Workplane("XY")
        wire = (
            wp.moveTo(t1[0], t1[1])
              .lineTo(t1s[0], t1s[1])
              .threePointArc(
                  # Midpoint for arc: use angle halfway between t1s and t2s
                  (
                      c2[0] + R2 * math.cos(math.radians((angle_t1s + angle_t2s) / 2)),
                      c2[1] + R2 * math.sin(math.radians((angle_t1s + angle_t2s) / 2))
                  ),
                  (t2s[0], t2s[1])
              )
              .lineTo(t2[0], t2[1])
              .threePointArc(
                  (
                      c1[0] + R1 * math.cos(math.radians((angle_t2 + angle_t1) / 2)),
                      c1[1] + R1 * math.sin(math.radians((angle_t2 + angle_t1) / 2))
                  ),
                  (t1[0], t1[1])
              )
              .close()
        )
    
        # Extrude
        result = wire.extrude(width)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00037276/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00037276/gpt_generated.step')
