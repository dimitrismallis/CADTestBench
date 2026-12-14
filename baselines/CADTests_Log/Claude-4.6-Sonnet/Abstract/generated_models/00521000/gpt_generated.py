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
        outer_radius = 15.0      # mm
        inner_radius = 12.0      # mm
        ring_width = outer_radius - inner_radius  # 3 mm
        ring_height = 4.0        # mm
        hole_diameter = 1.5      # mm (< ring_width = 3 mm)
        hole_radius = hole_diameter / 2.0
        mid_radius = (outer_radius + inner_radius) / 2.0  # 13.5 mm
    
        print(f"[Params] outer_radius={outer_radius}, inner_radius={inner_radius}, ring_width={ring_width}")
        print(f"[Params] ring_height={ring_height}, hole_diameter={hole_diameter}, mid_radius={mid_radius}")
        print(f"[Params] hole_diameter < ring_width: {hole_diameter < ring_width}")
        # Note: cq.cylinder() is centered at workplane origin by default
        # So ring spans Z from -ring_height/2 to +ring_height/2, center of mass Z = 0
    
        # --- Step 1: Create the outer cylinder ---
        # cylinder() is centered, so it spans -2 to +2 in Z
        outer_cyl = cq.Workplane("XY").cylinder(ring_height, outer_radius)
    
        # --- Debug: Step 1 ---
        bb = outer_cyl.val().BoundingBox()
        print(f"\n[Step 1 - Outer Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Outer Cylinder] zmin={bb.zmin:.2f}, zmax={bb.zmax:.2f}")
        print(f"[Step 1 - Outer Cylinder] Expected: x={2*outer_radius:.2f}, y={2*outer_radius:.2f}, z={ring_height:.2f}")
        vol_outer = math.pi * outer_radius**2 * ring_height
        print(f"[Step 1 - Outer Cylinder] Volume: {outer_cyl.val().Volume():.4f} (expected: {vol_outer:.4f})")
        print(f"[Step 1 - Outer Cylinder] {'PASS' if abs(bb.xlen - 2*outer_radius) < 0.01 else 'MISMATCH: x dimension'}")
    
        # --- Step 2: Subtract inner cylinder to create ring ---
        # Make inner cylinder slightly taller to ensure clean boolean cut
        inner_cyl = cq.Workplane("XY").cylinder(ring_height + 2, inner_radius)
        ring = outer_cyl.cut(inner_cyl)
    
        # --- Debug: Step 2 ---
        bb = ring.val().BoundingBox()
        print(f"\n[Step 2 - Ring] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Ring] zmin={bb.zmin:.2f}, zmax={bb.zmax:.2f}")
        print(f"[Step 2 - Ring] Expected: x={2*outer_radius:.2f}, y={2*outer_radius:.2f}, z={ring_height:.2f}")
        vol_ring = math.pi * (outer_radius**2 - inner_radius**2) * ring_height
        print(f"[Step 2 - Ring] Volume: {ring.val().Volume():.4f} (expected: {vol_ring:.4f})")
        print(f"[Step 2 - Ring] Faces: {ring.faces().size()}")
        cyl_faces = ring.faces("%Cylinder").size()
        print(f"[Step 2 - Ring] Cylindrical faces: {cyl_faces} (expected: 2 - inner and outer)")
        vol_match = abs(ring.val().Volume() - vol_ring) / vol_ring < 0.01
        print(f"[Step 2 - Ring] {'PASS' if vol_match else 'MISMATCH: volume'}")
    
        # --- Step 3: Create three holes in triangular formation ---
        # Holes at 0°, 120°, 240° at mid_radius from center, drilled through Z axis
        angles_deg = [0, 120, 240]
        hole_positions = [
            (mid_radius * math.cos(math.radians(a)), mid_radius * math.sin(math.radians(a)))
            for a in angles_deg
        ]
        print(f"\n[Step 3 - Holes] Hole positions: {[(round(x,3), round(y,3)) for x,y in hole_positions]}")
        print(f"[Step 3 - Holes] Hole diameter: {hole_diameter} mm, ring_width: {ring_width} mm")
        print(f"[Step 3 - Holes] hole_diameter < ring_width: {hole_diameter < ring_width}")
    
        # Use pushPoints to place holes at the three positions on the top face
        result = (
            ring
            .faces(">Z").workplane()
            .pushPoints(hole_positions)
            .hole(hole_diameter)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 3 - Ring with Holes] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 3 - Ring with Holes] zmin={bb.zmin:.2f}, zmax={bb.zmax:.2f}")
        vol_holes = 3 * math.pi * hole_radius**2 * ring_height
        vol_expected = vol_ring - vol_holes
        actual_vol = result.val().Volume()
        print(f"[Step 3 - Ring with Holes] Volume: {actual_vol:.4f} (expected: ~{vol_expected:.4f})")
        cyl_faces_after = result.faces("%Cylinder").size()
        print(f"[Step 3 - Ring with Holes] Cylindrical faces: {cyl_faces_after} (expected: 5 = 2 ring + 3 holes)")
        total_faces = result.faces().size()
        print(f"[Step 3 - Ring with Holes] Total faces: {total_faces}")
        vol_ok = abs(actual_vol - vol_expected) / vol_expected < 0.02
        print(f"[Step 3 - Ring with Holes] {'PASS' if vol_ok else 'MISMATCH: volume after holes'}")
    
        # Check center of mass - cylinder is centered at Z=0, so CoM Z should be ~0
        com = cq.Shape.centerOfMass(result.val())
        print(f"\n[Step 3 - CoM] Center of mass: x={com.x:.4f}, y={com.y:.4f}, z={com.z:.4f}")
        print(f"[Step 3 - CoM] Expected: x~0, y~0, z~0 (cylinder centered at origin)")
        print(f"[Step 3 - CoM] {'PASS' if abs(com.z) < 0.1 else 'MISMATCH: CoM Z not near 0'}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - 2*outer_radius) < TOL, \
            f"X extent: expected {2*outer_radius:.2f}, got {bb.xlen:.2f}"
        assert abs(bb.ylen - 2*outer_radius) < TOL, \
            f"Y extent: expected {2*outer_radius:.2f}, got {bb.ylen:.2f}"
        assert abs(bb.zlen - ring_height) < TOL, \
            f"Z extent: expected {ring_height:.2f}, got {bb.zlen:.2f}"
    
        # Ring spans from -ring_height/2 to +ring_height/2 (cylinder is centered)
        assert abs(bb.zmin - (-ring_height/2)) < TOL, \
            f"Z min: expected {-ring_height/2:.2f}, got {bb.zmin:.2f}"
        assert abs(bb.zmax - (ring_height/2)) < TOL, \
            f"Z max: expected {ring_height/2:.2f}, got {bb.zmax:.2f}"
    
        # Volume check: ring volume minus 3 holes
        vol_ring_calc = math.pi * (outer_radius**2 - inner_radius**2) * ring_height
        vol_holes_calc = 3 * math.pi * hole_radius**2 * ring_height
        vol_final_expected = vol_ring_calc - vol_holes_calc
        actual_vol = result.val().Volume()
        assert abs(actual_vol - vol_final_expected) / vol_final_expected < 0.02, \
            f"Volume: expected ~{vol_final_expected:.2f}, got {actual_vol:.2f}"
    
        # Cylindrical faces: 2 (inner/outer ring) + 3 (holes) = 5
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count == 5, \
            f"Cylindrical faces: expected 5 (2 ring + 3 holes), got {cyl_count}"
    
        # Hole diameter < ring width
        assert hole_diameter < ring_width, \
            f"Hole diameter {hole_diameter} must be < ring width {ring_width}"
    
        # Ring width check
        assert abs(ring_width - 3.0) < TOL, \
            f"Ring width: expected 3.0, got {ring_width:.2f}"
    
        # Holes in triangular formation: 3 hole cylindrical faces
        hole_cyl_faces = cyl_count - 2  # subtract inner and outer ring faces
        assert hole_cyl_faces == 3, \
            f"Hole cylindrical faces: expected 3, got {hole_cyl_faces}"
    
        # Center of mass: cylinder is centered at Z=0, so CoM should be near (0, 0, 0)
        # The three holes are at 120° apart (symmetric), so X and Y CoM should be ~0
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < 0.5, \
            f"Center of mass X: expected ~0, got {com.x:.4f}"
        assert abs(com.y) < 0.5, \
            f"Center of mass Y: expected ~0, got {com.y:.4f}"
        assert abs(com.z) < TOL, \
            f"Center of mass Z: expected ~0.0 (cylinder centered at origin), got {com.z:.4f}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00521000/gpt_generated.stl')
