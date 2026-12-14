import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        side = 40.0         # mm (equilateral triangle side length)
        height = 10.0       # mm extrusion height
        TOL = 1e-2
    
        # --- Step 1: Create 2D triangle profile (equilateral) on XY ---
        # CadQuery polygon(diameter) uses circumscribed circle diameter.
        # For an equilateral triangle: side = sqrt(3) * R, where R is circumradius.
        # So diameter = 2R = 2*side/sqrt(3)
        tri_diam = 2.0 * side / math.sqrt(3.0)
    
        wp = cq.Workplane("XY").polygon(3, tri_diam)
    
        # --- Debug: Step 1 ---
        # Note: before extrude, there is no solid volume; inspect pending wire bbox via workplane objects.
        pending_count = wp.size()
        print(f"[Step 1 - Triangle profile] Workplane stack size: {pending_count} (expected: >= 1 pending wire)")
        # Try to inspect the wire/face if present
        try:
            shp = wp.val()
            bb = shp.BoundingBox()
            print(f"[Step 1 - Triangle profile] BoundingBox (wire/face): x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f} (expected z ~ 0)")
            print(f"[Step 1 - Triangle profile] Shape type volume (should be 0 for wire/face): {getattr(shp, 'Volume', lambda: 0.0)():.2f}")
            print(f"[Step 1 - Triangle profile] PASS? {'PASS' if bb.zlen < 1e-6 else 'MISMATCH: profile not planar'}")
        except Exception as e:
            print(f"[Step 1 - Triangle profile] Could not inspect pending geometry via val(): {e}")
    
        # --- Step 2: Extrude triangle to create 3D prism ---
        result = wp.extrude(height)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        faces_total = result.faces().size()
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f} (expected z={height:.2f})")
        print(f"[Step 2 - Extrude] Volume: {vol:.2f}")
        print(f"[Step 2 - Extrude] Faces total: {faces_total} (expected: 5 for triangular prism)")
        print(f"[Step 2 - Extrude] Planar faces: {planar_faces} (expected: 5; all faces are planar on a prism)")
        print(f"[Step 2 - Extrude] PASS? {'PASS' if abs(bb.zlen - height) < TOL else 'MISMATCH: extrusion height wrong'}")
    
        # --- Final object verification ---
        # 1) Overall bounding box height
        assert abs(bb.zlen - height) < TOL, f"Z size: expected {height}, got {bb.zlen}"
    
        # 2) Expected volume = area(triangle) * height, for equilateral triangle area = (sqrt(3)/4)*side^2
        expected_area = (math.sqrt(3.0) / 4.0) * side * side
        expected_vol = expected_area * height
        assert abs(vol - expected_vol) / expected_vol < 0.01, f"Volume: expected ~{expected_vol}, got {vol}"
    
        # 3) Face counts for a simple triangular prism: 2 triangle ends + 3 rectangular side faces = 5
        assert result.faces().size() == 5, f"Face count: expected 5, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 5, f"Planar face count: expected 5, got {result.faces('%Plane').size()}"
    
        # 4) Top and bottom faces exist
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00001977/gpt_generated.stl')
