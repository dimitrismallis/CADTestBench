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
        # Parameters (units as given by prompt)
        side_len = 1.5
        height = 0.016238
        n_sides = 6
    
        # For a regular hexagon: circumradius R = side length s
        R = side_len
        diameter = 2.0 * R  # polygon(nSides, diameter)
    
        # --- Step 1: Create 2D regular hexagon wire on XY plane ---
        wp_profile = cq.Workplane("XY").polygon(n_sides, diameter)
    
        # --- Debug: Step 1 ---
        # polygon() yields a closed wire on the stack (pending wire).
        shape1 = wp_profile.val()
        bb1 = shape1.BoundingBox()
        print(f"[Step 1 - Hex wire] Stack size: {wp_profile.size()} (expected: 1 wire)")
        print(f"[Step 1 - Hex wire] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f} (expected: z~0)")
        print(f"[Step 1 - Hex wire] Edges: {wp_profile.edges().size()} (expected: 6)")
        print(f"[Step 1 - Hex wire] Faces: {wp_profile.faces().size()} (expected: 0 before extrude)")
        pass_cond1 = (wp_profile.edges().size() == 6 and bb1.zlen < 1e-9)
        print(f"[Step 1 - Hex wire] {'PASS' if pass_cond1 else 'MISMATCH: wire not planar and/or not 6 edges'}")
    
        # --- Step 2: Extrude to create hexagonal prism ---
        result = wp_profile.extrude(height)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        faces2 = result.faces().size()
        cyl_faces2 = result.faces("%Cylinder").size()
        plane_faces2 = result.faces("%Plane").size()
    
        # Analytical expectations
        area_hex = (3.0 * math.sqrt(3.0) / 2.0) * (side_len ** 2)
        expected_vol = area_hex * height
    
        print(f"[Step 2 - Extrude prism] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f} (expected: z={height})")
        print(f"[Step 2 - Extrude prism] Volume: {vol2:.9f} (expected: {expected_vol:.9f})")
        print(f"[Step 2 - Extrude prism] Faces total: {faces2} (expected: 8 for hex prism)")
        print(f"[Step 2 - Extrude prism] Planar faces: {plane_faces2} (expected: 8)")
        print(f"[Step 2 - Extrude prism] Cylindrical faces: {cyl_faces2} (expected: 0)")
        pass_cond2 = (abs(bb2.zlen - height) < 1e-6 and faces2 == 8 and cyl_faces2 == 0 and plane_faces2 == 8)
        print(f"[Step 2 - Extrude prism] {'PASS' if pass_cond2 else 'MISMATCH: height/faces/type counts differ'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Height and placement (extrude from z=0 to z=+height)
        assert abs(bb.zlen - height) < 1e-6, f"Height (Z): expected {height}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < 1e-6, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - height) < 1e-6, f"Z max: expected {height}, got {bb.zmax}"
    
        # Face counts/types for a simple prism: 6 side faces + top + bottom = 8 planar faces
        assert result.faces().size() == 8, f"Face count: expected 8, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 8, f"Planar faces: expected 8, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume check
        vol = solid.Volume()
        rel_err = abs(vol - expected_vol) / expected_vol
        assert rel_err < 1e-6, f"Volume: expected {expected_vol}, got {vol}, rel_err={rel_err}"
    
        # Symmetry / centroid checks
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-7 and abs(com.y) < 1e-7, (
            f"Center of mass XY: expected near (0,0), got ({com.x}, {com.y})"
        )
        assert abs(com.z - height / 2.0) < 1e-7, f"Center of mass Z: expected {height/2.0}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00009823/gpt_generated.stl')
