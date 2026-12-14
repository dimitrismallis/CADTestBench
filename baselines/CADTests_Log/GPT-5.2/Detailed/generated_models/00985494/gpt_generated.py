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
        # Parameters (units as provided)
        Lb = 0.495408   # bottom/base length
        Lt = 0.148743   # top length
        H  = 0.233091   # trapezium height
        W  = 0.744939   # prism extrusion width (along +Z)
    
        # --- Step 1: Create centered trapezium profile on XY plane ---
        # Bottom base at y=-H/2, top base at y=+H/2, centered about X=0 (isosceles/regular trapezium).
        pts = [
            (-Lb/2, -H/2),
            ( Lb/2, -H/2),
            ( Lt/2,  H/2),
            (-Lt/2,  H/2),
        ]
    
        profile = cq.Workplane("XY").polyline(pts).close()
    
        # --- Debug: Step 1 ---
        obj1 = profile.val()  # should be a Wire
        bb1 = obj1.BoundingBox()
        print(f"[Step 1 - Trapezium wire] BB xlen={bb1.xlen:.6f}, ylen={bb1.ylen:.6f}, zlen={bb1.zlen:.6f}")
        print(f"[Step 1 - Trapezium wire] Expected xlen={Lb:.6f}, ylen={H:.6f}, zlen≈0")
        edge_cnt = profile.edges().size()
        print(f"[Step 1 - Trapezium wire] Edges selected: {edge_cnt} (expected: 4)")
        pass_dim = (abs(bb1.xlen - Lb) < 1e-5) and (abs(bb1.ylen - H) < 1e-5)
        print(f"[Step 1 - Trapezium wire] {'PASS' if pass_dim and edge_cnt == 4 else 'MISMATCH: profile dims/edges wrong'}")
    
        # --- Step 2: Extrude the trapezium to form a prism (width W along +Z) ---
        # In this CQ API, extrude goes from the sketch plane in +Z by default.
        result = profile.extrude(W)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        area_trap = (Lb + Lt) * 0.5 * H
        expected_vol = area_trap * W
        print(f"[Step 2 - Extrude prism] BB xlen={bb2.xlen:.6f}, ylen={bb2.ylen:.6f}, zlen={bb2.zlen:.6f}")
        print(f"[Step 2 - Extrude prism] Expected xlen={Lb:.6f}, ylen={H:.6f}, zlen={W:.6f}")
        print(f"[Step 2 - Extrude prism] zmin={bb2.zmin:.6f}, zmax={bb2.zmax:.6f} (expected: 0 .. {W:.6f})")
        print(f"[Step 2 - Extrude prism] Volume={solid2.Volume():.9f}, expected={expected_vol:.9f}")
        print(f"[Step 2 - Extrude prism] Faces={result.faces().size()} (expected: 6 for a prism)")
        pass_bb = (abs(bb2.xlen - Lb) < 1e-5) and (abs(bb2.ylen - H) < 1e-5) and (abs(bb2.zlen - W) < 1e-5)
        pass_z = (abs(bb2.zmin - 0.0) < 1e-5) and (abs(bb2.zmax - W) < 1e-5)
        pass_faces = (result.faces().size() == 6)
        pass_vol = abs(solid2.Volume() - expected_vol) / expected_vol < 1e-4
        print(f"[Step 2 - Extrude prism] {'PASS' if (pass_bb and pass_z and pass_faces and pass_vol) else 'MISMATCH: extrude result not as expected'}")
    
        # --- Final object verification ---
        TOL_BB = 1e-5
        TOL_CENTER = 1e-6
        TOL_VOL_REL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box checks
        assert abs(bb.xlen - Lb) < TOL_BB, f"Overall X length: expected {Lb}, got {bb.xlen}"
        assert abs(bb.ylen - H) < TOL_BB, f"Overall Y length: expected {H}, got {bb.ylen}"
        assert abs(bb.zlen - W) < TOL_BB, f"Overall Z length: expected {W}, got {bb.zlen}"
    
        # Centering checks in XY: centered about origin
        cx = (bb.xmin + bb.xmax) * 0.5
        cy = (bb.ymin + bb.ymax) * 0.5
        assert abs(cx) < TOL_CENTER, f"Centered in X: expected center ~0, got {cx}"
        assert abs(cy) < TOL_CENTER, f"Centered in Y: expected center ~0, got {cy}"
    
        # Z extent check: extrude from z=0 to z=W
        assert abs(bb.zmin - 0.0) < TOL_BB, f"Z min: expected 0 (extrude from sketch plane), got {bb.zmin}"
        assert abs(bb.zmax - W) < TOL_BB, f"Z max: expected {W}, got {bb.zmax}"
    
        # Face/solid sanity
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Faces: expected 6 (2 bases + 4 sides), got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
    
        # Volume check against analytic trapezium area * width
        expected_volume = area_trap * W
        actual_volume = solid.Volume()
        assert abs(actual_volume - expected_volume) / expected_volume < TOL_VOL_REL, (
            f"Volume: expected {expected_volume}, got {actual_volume}"
        )
    
        # Check that top and bottom faces exist at z=0 and z=W
        top_faces = result.faces(">Z")
        bot_faces = result.faces("<Z")
        assert top_faces.size() == 1, f"Top face count: expected 1, got {top_faces.size()}"
        assert bot_faces.size() == 1, f"Bottom face count: expected 1, got {bot_faces.size()}"
        z_top = top_faces.val().CenterOfBoundBox().z
        z_bot = bot_faces.val().CenterOfBoundBox().z
        assert abs(z_bot - 0.0) < TOL_BB, f"Bottom face Z: expected ~0, got {z_bot}"
        assert abs(z_top - W) < TOL_BB, f"Top face Z: expected ~{W}, got {z_top}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00985494/gpt_generated.stl')
