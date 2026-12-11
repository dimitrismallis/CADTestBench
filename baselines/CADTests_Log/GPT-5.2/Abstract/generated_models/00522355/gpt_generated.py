import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        outer_r = 30.0
        inner_r = 25.0
        height = 60.0
    
        bottom_thk = 3.0  # thickness of the "closing" disk (bottom cap)
        tiny_hole_r = 1.0 # tiny hollow circle radius (hole)
    
        TOL = 1e-2
    
        # --- Step 1: Large hollow cylinder (tube) by extruding an annulus ---
        tube = (
            cq.Workplane("XY")
            .circle(outer_r)
            .circle(inner_r)
            .extrude(height)
        )
    
        # --- Debug: Step 1 ---
        bb = tube.val().BoundingBox()
        tube_vol = tube.val().Volume()
        expected_tube_vol = math.pi * (outer_r**2 - inner_r**2) * height
        print(f"[Step 1 - Tube] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected=({2*outer_r:.2f},{2*outer_r:.2f},{height:.2f})")
        print(f"[Step 1 - Tube] Volume={tube_vol:.2f} expected~{expected_tube_vol:.2f}")
        print(f"[Step 1 - Tube] Faces total={tube.faces().size()} planar={tube.faces('%Plane').size()} cylindrical={tube.faces('%Cylinder').size()} (expect cylindrical=2: OD+ID)")
        print(f"[Step 1 - Tube] {'PASS' if abs(bb.xlen-2*outer_r)<TOL and abs(bb.zlen-height)<TOL and tube.faces('%Cylinder').size()==2 else 'MISMATCH'}")
    
        # --- Step 2: Create a circle at the bottom to close it (add bottom cap) ---
        # Build a disk on the bottom face (<Z) and extrude upward by bottom_thk
        capped = (
            tube
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .circle(outer_r)
            .extrude(bottom_thk, combine=True)
        )
    
        # --- Debug: Step 2 ---
        bb = capped.val().BoundingBox()
        capped_vol = capped.val().Volume()
        # Cap volume is the full disk volume, but note that it overlaps exactly at z=0 face only (no volume overlap),
        # so expected total volume = tube_vol + disk_vol
        cap_vol = math.pi * (outer_r**2) * bottom_thk
        expected_capped_vol = expected_tube_vol + cap_vol
        print(f"[Step 2 - Bottom cap] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected z~{height+bottom_thk:.2f}")
        print(f"[Step 2 - Bottom cap] Volume={capped_vol:.2f} expected~{expected_capped_vol:.2f}")
        print(f"[Step 2 - Bottom cap] Faces total={capped.faces().size()} cylindrical={capped.faces('%Cylinder').size()} (expect still 2)")
        print(f"[Step 2 - Bottom cap] {'PASS' if abs(bb.zlen-(height+bottom_thk))<TOL and capped.faces('%Cylinder').size()==2 else 'MISMATCH'}")
    
        # --- Step 3: Tiny hollow circle in the middle of the circle (small through-hole in the cap) ---
        # Cut a small hole from the very bottom face through the cap thickness.
        result = (
            capped
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .hole(2*tiny_hole_r, depth=bottom_thk)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        result_vol = result.val().Volume()
        tiny_hole_vol = math.pi * (tiny_hole_r**2) * bottom_thk
        expected_result_vol = expected_capped_vol - tiny_hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        # expected cylinders: outer wall + inner wall + tiny hole = 3 cylindrical faces
        print(f"[Step 3 - Tiny hole] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected=({2*outer_r:.2f},{2*outer_r:.2f},{height+bottom_thk:.2f})")
        print(f"[Step 3 - Tiny hole] Volume={result_vol:.2f} expected~{expected_result_vol:.2f}")
        print(f"[Step 3 - Tiny hole] Cylindrical faces={cyl_faces} (expect 3: OD+ID+hole)")
        print(f"[Step 3 - Tiny hole] {'PASS' if abs(bb.xlen-2*outer_r)<TOL and abs(bb.zlen-(height+bottom_thk))<TOL and cyl_faces==3 else 'MISMATCH'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - 2*outer_r) < TOL, f"X size: expected {2*outer_r}, got {bb.xlen}"
        assert abs(bb.ylen - 2*outer_r) < TOL, f"Y size: expected {2*outer_r}, got {bb.ylen}"
        assert abs(bb.zlen - (height + bottom_thk)) < TOL, f"Z size: expected {height + bottom_thk}, got {bb.zlen}"
        assert abs(bb.zmin - (-bottom_thk/2)) < (bottom_thk + 1) , "Sanity check: bounding box zmin seems unexpected for a centered tube/cap build"
    
        # Ensure there is exactly one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Feature checks (cylindrical faces: OD, ID, and tiny hole)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 3, f"Cylindrical faces: expected 3 (OD, ID, tiny hole), got {cyl_faces}"
    
        # Volume check (allow small tolerance due to kernel ops)
        expected_vol = (math.pi * (outer_r**2 - inner_r**2) * height) + (math.pi * outer_r**2 * bottom_thk) - (math.pi * tiny_hole_r**2 * bottom_thk)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f} (rel err {rel_err:.3f})"
    
        # Hole existence check: a point on centerline within the cap thickness should be outside solid (in the hole)
        # Choose a point near bottom center inside the cap thickness.
        test_pt = (0, 0, -bottom_thk/2 + 0.2)
        assert not solid.isInside(test_pt, tolerance=1e-6), f"Tiny hole: expected center point {test_pt} to be outside solid (in void), but it is inside."
    
        # Cap existence check: a point inside the cap but outside the tiny hole should be inside solid
        cap_solid_pt = (tiny_hole_r + 2.0, 0, -bottom_thk/2 + 0.2)
        assert solid.isInside(cap_solid_pt, tolerance=1e-6), f"Bottom cap: expected point {cap_solid_pt} to be inside solid, but it is not."
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00522355/gpt_generated.stl')
