import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def circle_rect_intersection_area_grid(L, W, cx, cy, r, step=0.0005):
        """
        Approximate area of intersection between a circle and the rectangle:
          x in [-L/2, L/2], y in [-W/2, W/2]
        using a uniform grid of points (Riemann sum / occupancy).
        """
        xmin, xmax = -L/2.0, L/2.0
        ymin, ymax = -W/2.0, W/2.0
    
        nx = int(math.ceil((xmax - xmin) / step))
        ny = int(math.ceil((ymax - ymin) / step))
    
        inside = 0
        total = nx * ny
    
        # sample at cell centers
        for ix in range(nx):
            x = xmin + (ix + 0.5) * step
            dx = x - cx
            for iy in range(ny):
                y = ymin + (iy + 0.5) * step
                dy = y - cy
                if (dx*dx + dy*dy) <= r*r:
                    inside += 1
    
        return inside * (step * step), total
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as provided by user)
        L = 0.75
        W = 0.375
        H = 0.015611
    
        hole_d = 0.09375
        r = hole_d / 2.0
        pad = 0.015625
    
        TOL_DIM = 1e-9
    
        # Hole center location (box centered at origin)
        hole_x = (L / 2.0) - pad
        hole_y = (W / 2.0) - pad
    
        # --- Step 1: Create base rectangular prism (centered on origin) ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        base_vol = result.val().Volume()
        expected_base_vol = L * W * H
        print(f"[Step 1 - Base] BoundingBox (x,y,z)=({bb.xlen:.6f},{bb.ylen:.6f},{bb.zlen:.6f}) expected=({L:.6f},{W:.6f},{H:.6f})")
        print(f"[Step 1 - Base] Volume={base_vol:.9f} expected={expected_base_vol:.9f}")
        print(f"[Step 1 - Base] Faces={result.faces().size()} expected=6")
        print(f"[Step 1 - Base] PASS? {abs(bb.xlen-L)<TOL_DIM and abs(bb.ylen-W)<TOL_DIM and abs(bb.zlen-H)<TOL_DIM}")
    
        # --- Step 2: Cut circular hole (intersection with plate may be partial due to corner overlap) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(hole_x, hole_y)
            .circle(r)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        cyl_faces = result.faces("%CYLINDER").size()
        removed = expected_base_vol - vol2
        ideal_removed = math.pi * r * r * H
        print(f"[Step 2 - Hole] Hole center (x,y)=({hole_x:.6f},{hole_y:.6f}) pad={pad:.6f} radius={r:.6f}")
        print(f"[Step 2 - Hole] BoundingBox (x,y,z)=({bb2.xlen:.6f},{bb2.ylen:.6f},{bb2.zlen:.6f}) expected unchanged=({L:.6f},{W:.6f},{H:.6f})")
        print(f"[Step 2 - Hole] Volume={vol2:.9f} removed={removed:.9f} ideal_full_circle_removed={ideal_removed:.9f}")
        print(f"[Step 2 - Hole] Cylindrical faces={cyl_faces} expected=1")
        print(f"[Step 2 - Hole] PASS? {abs(bb2.xlen-L)<TOL_DIM and abs(bb2.ylen-W)<TOL_DIM and abs(bb2.zlen-H)<TOL_DIM and cyl_faces==1 and vol2 < expected_base_vol}")
    
        # --- Step 3: Compute expected removed volume based on circle∩rectangle intersection area ---
        # Use grid approximation; step chosen small relative to dimensions, but not too slow.
        area_int, samples = circle_rect_intersection_area_grid(L, W, hole_x, hole_y, r, step=0.0005)
        expected_removed = area_int * H
        expected_final_vol = expected_base_vol - expected_removed
    
        # --- Debug: Step 3 ---
        print(f"[Step 3 - ExpectedRemoval] Grid samples={samples}, area_intersection≈{area_int:.9f}")
        print(f"[Step 3 - ExpectedRemoval] expected_removed≈{expected_removed:.9f}, expected_final_vol≈{expected_final_vol:.9f}")
        print(f"[Step 3 - ExpectedRemoval] actual_removed={expected_base_vol - vol2:.9f}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions unchanged
        assert abs(bb.xlen - L) < TOL_DIM, f"X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL_DIM, f"Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL_DIM, f"Z height: expected {H}, got {bb.zlen}"
    
        # Ensure one solid body
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Hole existence: should introduce exactly one cylindrical face (through-hole wall)
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1, got {cyl_faces}"
    
        # Volume check vs computed intersection area (allow small numeric+grid error)
        actual_final_vol = solid.Volume()
        rel_err = abs(actual_final_vol - expected_final_vol) / expected_base_vol
        assert rel_err < 0.005, (
            f"Volume: expected ~{expected_final_vol}, got {actual_final_vol}; "
            f"relative-to-base error {rel_err:.6f}"
        )
    
        # Placement checks:
        # Hole center should be void at mid-plane
        assert not solid.isInside((hole_x, hole_y, 0.0), tolerance=1e-7), (
            "Hole void check: point at hole center should be outside material, but isInside=True"
        )
    
        # A point clearly away from hole should be solid (use center of plate)
        assert solid.isInside((0.0, 0.0, 0.0), tolerance=1e-7), (
            "Material check: expected plate center to be inside solid, but isInside=False"
        )
    
        # Through-check: Z-line at hole center should intersect at least two faces (top and bottom openings)
        faces_hit = solid.facesIntersectedByLine((hole_x, hole_y, 0.0), (0, 0, 1))
        assert len(faces_hit) >= 2, f"Hole thru check: expected >=2 faces hit, got {len(faces_hit)}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00672352/gpt_generated.stl')
