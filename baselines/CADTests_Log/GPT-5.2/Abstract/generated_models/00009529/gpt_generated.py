import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # ---------------- Parameters ----------------
        # Base rectangle (length ~ 3x width)
        W = 20.0                 # rectangle width (Y)
        L = 60.0                 # rectangle length (X) -> exactly 3x
        H_rect = 10.0            # rectangle extrusion height (Z)
    
        # Squares: areas smaller than rectangle top area (L*W)
        # Let right square side = sR, left square area = 0.25 * right area => sL = 0.5 * sR
        sR = 16.0                # right square side length
        sL = 0.5 * sR            # left square side length (=> area 1/4 of right)
    
        # Heights: right extruded twice left
        hL = 6.0
        hR = 2.0 * hL
    
        # ---------------- Step 1: Base extruded rectangle ----------------
        result = cq.Workplane("XY").box(L, W, H_rect, centered=True)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = L * W * H_rect
        print(f"[Step 1 - Base rectangle] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected=({L:.2f},{W:.2f},{H_rect:.2f})")
        print(f"[Step 1 - Base rectangle] Volume={vol:.2f} expected={expected_vol:.2f}")
        print(f"[Step 1 - Base rectangle] Faces={result.faces().size()} expected=6")
        print(f"[Step 1 - Base rectangle] PASS={abs(bb.xlen-L)<1e-6 and abs(bb.ylen-W)<1e-6 and abs(bb.zlen-H_rect)<1e-6}")
    
        # ---------------- Step 2: Add left smaller square prism, connected to left edge ----------------
        # Place its center so its +X face coincides with rectangle -X face:
        # rect left face at x = -L/2; square half-side = sL/2; center_x = -L/2 - sL/2
        left_center_x = -L/2.0 - sL/2.0
        left_prism = cq.Workplane("XY").center(left_center_x, 0).box(sL, sL, hL, centered=True)
        result = result.union(left_prism)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = (L * W * H_rect) + (sL * sL * hL)
        # note: union shares a face but no overlap volume, so volumes add
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Left square prism] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f})")
        print(f"[Step 2 - Left square prism] Volume={vol:.2f} expected~={expected_vol:.2f}")
        print(f"[Step 2 - Left square prism] Faces={result.faces().size()} (should be >6)")
        print(f"[Step 2 - Left square prism] CylFaces={cyl_faces} expected=0")
        print(f"[Step 2 - Left square prism] PASS={abs(vol-expected_vol)/expected_vol < 1e-6 and cyl_faces==0}")
    
        # ---------------- Step 3: Add right larger square prism, connected to right edge ----------------
        right_center_x = L/2.0 + sR/2.0
        right_prism = cq.Workplane("XY").center(right_center_x, 0).box(sR, sR, hR, centered=True)
        result = result.union(right_prism)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = (L * W * H_rect) + (sL * sL * hL) + (sR * sR * hR)
        print(f"[Step 3 - Right square prism] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected xlen={(L+sL+sR):.2f}")
        print(f"[Step 3 - Right square prism] Volume={vol:.2f} expected~={expected_vol:.2f}")
        print(f"[Step 3 - Right square prism] Faces={result.faces().size()} (should be > Step2)")
        # quick check of max Z (should be max of the three half-heights since centered at Z=0)
        expected_zlen = max(H_rect, hL, hR)
        print(f"[Step 3 - Right square prism] Z extent={bb.zlen:.2f} expected={expected_zlen:.2f}")
        print(f"[Step 3 - Right square prism] PASS={abs(bb.xlen-(L+sL+sR))<1e-6 and abs(vol-expected_vol)/expected_vol < 1e-6}")
    
        # ---------------- Final object verification ----------------
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents: connected left/right should add to total x length
        expected_xlen = L + sL + sR
        expected_ylen = max(W, sL, sR)
        expected_zlen = max(H_rect, hL, hR)
    
        assert abs(bb.xlen - expected_xlen) < TOL, f"Overall X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Overall Y length: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"Overall Z length: expected {expected_zlen}, got {bb.zlen}"
    
        # Volume should be sum (no overlap volume, only face contact)
        expected_vol = (L * W * H_rect) + (sL * sL * hL) + (sR * sR * hR)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Base rectangle aspect ratio approx 3:1
        assert abs((L / W) - 3.0) < 1e-9, f"Rectangle L/W ratio: expected 3.0, got {L/W}"
    
        # Square top face areas vs rectangle top face area
        rect_top_area = L * W
        right_sq_area = sR * sR
        left_sq_area = sL * sL
        assert right_sq_area < rect_top_area, f"Right square area must be < rectangle area: {right_sq_area} vs {rect_top_area}"
        assert left_sq_area < rect_top_area, f"Left square area must be < rectangle area: {left_sq_area} vs {rect_top_area}"
    
        # Left square area is 75% smaller than right => left = 0.25 * right
        assert abs(left_sq_area - 0.25 * right_sq_area) < 1e-9, f"Area ratio: expected left={0.25*right_sq_area}, got {left_sq_area}"
    
        # Extrude heights ratio: right is twice left
        assert abs(hR - 2.0 * hL) < 1e-9, f"Height ratio: expected hR=2*hL ({2*hL}), got {hR}"
    
        # Connectivity: ensure solid intersects lines crossing each interface plane at y=0, z=0
        # Interface planes at x=-L/2 and x=+L/2 should pass through interior.
        assert solid.isInside((-L/2.0 - 1e-3, 0, 0), tolerance=1e-6), "Point just left of left interface should be inside (left square)"
        assert solid.isInside((-L/2.0 + 1e-3, 0, 0), tolerance=1e-6), "Point just right of left interface should be inside (rectangle)"
        assert solid.isInside(( L/2.0 - 1e-3, 0, 0), tolerance=1e-6), "Point just left of right interface should be inside (rectangle)"
        assert solid.isInside(( L/2.0 + 1e-3, 0, 0), tolerance=1e-6), "Point just right of right interface should be inside (right square)"
    
        # Should be purely prismatic (no cylinders)
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # At least one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00009529/gpt_generated.stl')
