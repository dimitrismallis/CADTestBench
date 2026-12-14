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
        side = 1.00328
        height = 0.271665
    
        rot_z_deg = 22.4
        rot_x_deg = -90.0
    
        tx, ty, tz = (-0.176576, 0.0, 0.286546)
    
        n = 8
    
        # --- Step 1: Compute circumradius and vertex list from side length ---
        # side s = 2*R*sin(pi/n) => R = s/(2*sin(pi/n))
        R = side / (2.0 * math.sin(math.pi / n))
        pts = [(R * math.cos(2.0 * math.pi * k / n), R * math.sin(2.0 * math.pi * k / n)) for k in range(n)]
    
        # --- Step 2: Create octagon profile and extrude ---
        result = cq.Workplane("XY").polyline(pts).close().extrude(height)
    
        # --- Step 3: Rotate (about Z, then about X) ---
        result = (
            result
            .rotate((0, 0, 0), (0, 0, 1), rot_z_deg)
            .rotate((0, 0, 0), (1, 0, 0), rot_x_deg)
        )
    
        # --- Step 4: Translate to final position ---
        result = result.translate((tx, ty, tz))
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Volume from side-length formula (regular n-gon):
        expected_area = n * (side ** 2) / (4.0 * math.tan(math.pi / n))
        expected_vol = expected_area * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) <= max(1e-6, 2e-3 * expected_vol), (
            f"Volume: expected {expected_vol:.9f}, got {actual_vol:.9f}"
        )
    
        # Planar faces: 2 ends + 8 sides
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 10, f"Planar face count: expected 10, got {planar_faces}"
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical face count: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Bounding box: after X-rotation, thickness axis aligns with global Y, so BB.ylen should equal height
        assert abs(bb.ylen - height) < 5e-3, f"BB ylen: expected ~{height:.6f}, got {bb.ylen:.6f}"
    
        # For the rotated octagon in the XZ plane, the AABB extents in X and Z depend on Z-rotation.
        # However, they must be between across-flats and across-corners of the original octagon:
        d_corner = 2.0 * R                       # across corners (circumdiameter)
        d_flat = 2.0 * R * math.cos(math.pi / n) # across flats (inradius*2)
    
        for axis_name, actual in [("xlen", bb.xlen), ("zlen", bb.zlen)]:
            assert (d_flat - 5e-3) <= actual <= (d_corner + 5e-3), (
                f"BB {axis_name}: expected in [{d_flat:.6f}, {d_corner:.6f}], got {actual:.6f}"
            )
    
        # Center of mass should be at translation target
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - tx) < TOL, f"Center of mass X: expected {tx}, got {com.x}"
        assert abs(com.y - ty) < TOL, f"Center of mass Y: expected {ty}, got {com.y}"
        assert abs(com.z - tz) < TOL, f"Center of mass Z: expected {tz}, got {com.z}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Topology sanity: octagonal prism edges count (should be stable here)
        edge_count = result.edges().size()
        assert edge_count == 24, f"Edge count: expected 24, got {edge_count}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00670441/gpt_generated.stl')
