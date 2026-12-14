import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def right_trap_wire(base_len, top_len, height):
        return (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base_len, 0)
            .lineTo(top_len, height)
            .lineTo(0, height)
            .close()
        )
    
    def create_trap_prism(base_len, top_len, height, width):
        return right_trap_wire(base_len, top_len, height).extrude(width)
    
    def create_cad() -> cq.Workplane:
        # Parameters
        b1, t1, h1, w1 = 1.11043, 0.55953, 0.625913, 1.0011
        b2, t2, h2, w2 = 1.27908, 0.619642, 0.75, 0.201835
    
        # First prism
        p1 = create_trap_prism(b1, t1, h1, w1)
    
        # Slanted edge vector in XY: (dx, dy)
        dx = (t1 - b1)
        dy = h1
    
        # Slanted face normal in XY can be (dy, -dx)
        n_xy = np.array([dy, -dx], dtype=float)
        n_xy /= np.linalg.norm(n_xy)
    
        # Point on slanted face (midpoint of slanted edge)
        p0_xy = np.array([(b1 + t1) * 0.5, h1 * 0.5], dtype=float)
    
        # Second prism
        p2 = create_trap_prism(b2, t2, h2, w2)
    
        # Rotate p2 so its left face (x=0) aligns with slanted face of p1.
        # Left face outward normal (approx) in local XY is (-1,0).
        # Want Rz(a)*(-1,0) == n_xy  => (-cos a, -sin a) == n_xy
        ang = math.degrees(math.atan2(-n_xy[1], -n_xy[0]))
        p2 = p2.rotate((0, 0, 0), (0, 0, 1), ang)
    
        # Pick a representative point on p2 left face in local coords: (0, h2/2) in XY.
        a = math.radians(ang)
        local_pt = np.array([0.0, h2 * 0.5], dtype=float)
        rot_pt_xy = np.array(
            [
                local_pt[0] * math.cos(a) - local_pt[1] * math.sin(a),
                local_pt[0] * math.sin(a) + local_pt[1] * math.cos(a),
            ],
            dtype=float,
        )
    
        # Signed distance from rot_pt to plane (line in XY) through p0 with normal n_xy
        dist = float(np.dot(rot_pt_xy - p0_xy, n_xy))
    
        # Shift along normal to bring onto the plane; small epsilon to keep it slightly "outside"
        eps = 0.001
        shift_xy = -(dist - eps) * n_xy
    
        # Align in Z: center p2 within p1 thickness
        dz = (w1 - w2) * 0.5
    
        p2 = p2.translate((float(shift_xy[0]), float(shift_xy[1]), dz))
    
        return p1.union(p2)
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00523882/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00523882/gpt_generated.step')
