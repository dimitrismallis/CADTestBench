import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        base_len = 200.0      # "long" dimension of the triangle (along X)
        tri_height = 40.0     # triangle height (along Y)
        thickness = 12.0      # extrusion distance (along +Z)
        TOL = 1e-3
    
        # -------------------------------------------------------------------------
        # Step 1: Create a 2D isosceles triangle wire on XY
        # Vertices:
        # (-base_len/2, 0), (base_len/2, 0), (0, tri_height)
        # -------------------------------------------------------------------------
        tri2d = (
            cq.Workplane("XY")
            .moveTo(-base_len / 2.0, 0.0)
            .lineTo(base_len / 2.0, 0.0)
            .lineTo(0.0, tri_height)
            .close()
        )
    
        # --- Debug: Step 1 ---
        # Build an inspection face from the produced closed wire
        wire = tri2d.wires().val()
        face = cq.Face.makeFromWires(wire)
    
        bb1 = face.BoundingBox()
        area1 = face.Area()
        expected_area = 0.5 * base_len * tri_height
    
        print(f"[Step 1 - Triangle 2D] BoundingBox (face): x={bb1.xlen:.3f}, y={bb1.ylen:.3f}, z={bb1.zlen:.3f}")
        print(f"[Step 1 - Triangle 2D] Expected: x={base_len:.3f}, y={tri_height:.3f}, z=0.000")
        print(f"[Step 1 - Triangle 2D] Area: {area1:.3f} (expected: {expected_area:.3f})")
        print(f"[Step 1 - Triangle 2D] Wire edges: {tri2d.edges().size()} (expected: 3)")
        print(
            "[Step 1 - Triangle 2D] "
            + ("PASS" if (abs(bb1.xlen - base_len) < 1e-6 and abs(bb1.ylen - tri_height) < 1e-6 and abs(area1 - expected_area) / expected_area < 1e-6)
               else "MISMATCH: 2D profile dims/area unexpected")
        )
    
        # -------------------------------------------------------------------------
        # Step 2: Extrude to a 3D triangular prism
        # -------------------------------------------------------------------------
        result = tri2d.extrude(thickness)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb2 = solid.BoundingBox()
        vol2 = solid.Volume()
        expected_vol = expected_area * thickness
    
        print(f"[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f}")
        print(f"[Step 2 - Extrude] Expected: x={base_len:.3f}, y={tri_height:.3f}, z={thickness:.3f}")
        print(f"[Step 2 - Extrude] Volume: {vol2:.3f} (expected: {expected_vol:.3f})")
        print(f"[Step 2 - Extrude] Faces total: {result.faces().size()} (expected: 5 for triangular prism)")
        print(
            "[Step 2 - Extrude] "
            + ("PASS" if (abs(bb2.xlen - base_len) < 1e-6 and abs(bb2.ylen - tri_height) < 1e-6 and abs(bb2.zlen - thickness) < 1e-6)
               else "MISMATCH: extruded dims unexpected")
        )
    
        # -------------------------------------------------------------------------
        # --- Final object verification ---
        # -------------------------------------------------------------------------
        final = result
        final_solid = final.val()
        bb = final_solid.BoundingBox()
        vol = final_solid.Volume()
    
        # Overall dimensions
        assert abs(bb.xlen - base_len) < TOL, f"Overall X length: expected {base_len}, got {bb.xlen}"
        assert abs(bb.ylen - tri_height) < TOL, f"Overall Y length: expected {tri_height}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z length: expected {thickness}, got {bb.zlen}"
    
        # Placement: base on y=0 and extrusion from z=0
        assert abs(bb.ymin - 0.0) < TOL, f"Y min: expected 0, got {bb.ymin}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
    
        # Symmetry about X=0 for isosceles triangle
        com = cq.Shape.centerOfMass(final_solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
    
        # Triangular prism should have 5 faces, all planar
        assert final.faces().size() == 5, f"Face count: expected 5, got {final.faces().size()}"
        assert final.faces("%Plane").size() == 5, f"Planar face count: expected 5, got {final.faces('%Plane').size()}"
    
        # Volume check
        assert abs(vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {vol}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00520453/gpt_generated.stl')
