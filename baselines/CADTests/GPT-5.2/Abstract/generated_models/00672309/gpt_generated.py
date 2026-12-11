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
        R = 10.0          # outer radius
        H = 8.0           # cylinder height (short)
        r = R / 2.0       # inner hole radius ~ half of outer
        s = 4.0           # square channel side length
    
        # --- Step 1: Outer cylinder ---
        result = cq.Workplane("XY").circle(R).extrude(H)
    
        # --- Step 2: Central through-hole ---
        result = result.faces(">Z").workplane().circle(r).cutThruAll()
    
        # --- Step 3: Square channel/keyway cut (touching OD) ---
        result = (
            result.faces(">Z")
            .workplane()
            .center(R - s / 2.0, 0.0)  # spans x in [R-s, R]
            .rect(s, s)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        BB_TOL = 0.30  # circular bbox numerical tolerance
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box should match OD envelope (cuts must not enlarge it)
        assert abs(bb.xlen - 2 * R) < BB_TOL, f"Overall X length: expected ~{2*R}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * R) < BB_TOL, f"Overall Y length: expected ~{2*R}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z length: expected {H}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - H) < TOL, f"Z max: expected {H}, got {bb.zmax}"
    
        # Also check bbox extrema are near +/-R (within tolerance)
        assert abs(bb.xmax - R) < BB_TOL, f"X max: expected ~{R}, got {bb.xmax}"
        assert abs(bb.xmin + R) < BB_TOL, f"X min: expected ~{-R}, got {bb.xmin}"
        assert abs(bb.ymax - R) < BB_TOL, f"Y max: expected ~{R}, got {bb.ymax}"
        assert abs(bb.ymin + R) < BB_TOL, f"Y min: expected ~{-R}, got {bb.ymin}"
    
        # Point-inside checks: bore removed, slot removed, material remains elsewhere
        pt_bore = (0.0, 0.0, H / 2.0)
        assert not solid.isInside(pt_bore, tolerance=1e-6), (
            f"Bore cut check: expected point {pt_bore} to be outside solid (in hole), "
            f"but isInside returned True"
        )
    
        pt_slot = (R - s / 2.0, 0.0, H / 2.0)
        assert not solid.isInside(pt_slot, tolerance=1e-6), (
            f"Slot cut check: expected point {pt_slot} to be outside solid (in channel), "
            f"but isInside returned True"
        )
    
        pt_mat = (-R + 0.5, 0.0, H / 2.0)
        assert solid.isInside(pt_mat, tolerance=1e-6), (
            f"Material check: expected point {pt_mat} to be inside solid, "
            f"but isInside returned False"
        )
    
        # Cylindrical faces: OD + ID
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (OD+ID), got {cyl_faces}"
    
        # Volume expectation: base annulus minus slot intersection with annulus (computed analytically)
        base_vol = math.pi * (R**2 - r**2) * H
    
        x0, x1 = R - s, R
        a = s / 2.0
    
        def slot_area_in_disk(radius: float) -> float:
            if radius <= 0:
                return 0.0
            ix0 = max(x0, -radius)
            ix1 = min(x1, radius)
            if ix1 <= ix0:
                return 0.0
    
            x_thresh = math.sqrt(max(radius * radius - a * a, 0.0))
    
            def int_sqrt(RR: float, x: float) -> float:
                # ∫ sqrt(R^2-x^2) dx
                return 0.5 * (x * math.sqrt(max(RR * RR - x * x, 0.0)) + RR * RR * math.asin(max(min(x / RR, 1.0), -1.0)))
    
            area = 0.0
            # rectangle-limited region
            ax0 = max(ix0, -x_thresh)
            ax1 = min(ix1, x_thresh)
            if ax1 > ax0:
                area += (2.0 * a) * (ax1 - ax0)
            # circle-limited region (near rim)
            bx0 = max(ix0, x_thresh)
            bx1 = ix1
            if bx1 > bx0:
                area += 2.0 * (int_sqrt(radius, bx1) - int_sqrt(radius, bx0))
            return area
    
        slot_area_annulus = slot_area_in_disk(R) - slot_area_in_disk(r)
        expected_vol = base_vol - slot_area_annulus * H
        actual_vol = solid.Volume()
    
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, (
            f"Volume: expected {expected_vol:.3f} (base {base_vol:.3f} - slot {slot_area_annulus*H:.3f}), "
            f"got {actual_vol:.3f}, rel_err {rel_err:.4f}"
        )
    
        # Bounding-box center check
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL, f"CenterOfBoundBox X: expected ~0, got {cbb.x}"
        assert abs(cbb.y) < TOL, f"CenterOfBoundBox Y: expected ~0, got {cbb.y}"
        assert abs(cbb.z - H / 2.0) < TOL, f"CenterOfBoundBox Z: expected {H/2.0}, got {cbb.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00672309/gpt_generated.stl')
