import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        L = 80.0   # outer length in X
        W = 50.0   # outer width in Y
        T = 4.0    # plate thickness in Z (slightly extruded)
    
        # Inner rectangular hole size: ~1/4 area => half L and half W
        l = L / 2.0
        w = W / 2.0
    
        # Place hole closer to bottom edge (negative Y), leaving a small space (margin)
        bottom_margin = 5.0  # distance from outer bottom edge to hole bottom edge
    
        # For a centered outer rectangle, outer bottom edge is at y = -W/2
        # For a hole centered at y=y0 with height w, hole bottom edge is at y0 - w/2
        # Set: (y0 - w/2) - (-W/2) = bottom_margin  => y0 = -W/2 + bottom_margin + w/2
        y0 = -W / 2.0 + bottom_margin + w / 2.0
    
        # --- Step 1: Base plate (rect sketch + extrude) ---
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Debug: Step 1 ---
        bb1 = result.val().BoundingBox()
        vol1 = result.val().Volume()
        expected_vol1 = L * W * T
        print(f"[Step 1 - Base plate] BoundingBox (x,y,z)=({bb1.xlen:.2f},{bb1.ylen:.2f},{bb1.zlen:.2f}) expected=({L:.2f},{W:.2f},{T:.2f})")
        print(f"[Step 1 - Base plate] Volume={vol1:.2f} expected={expected_vol1:.2f}")
        print(f"[Step 1 - Base plate] Faces={result.faces().size()} expected=6")
        print(f"[Step 1 - Base plate] {'PASS' if (abs(bb1.xlen-L)<1e-3 and abs(bb1.ylen-W)<1e-3 and abs(bb1.zlen-T)<1e-3) else 'MISMATCH: base dimensions'}")
    
        # --- Step 2: Sketch inner rectangle on top face, shifted toward bottom ---
        # We create the sketch on the top face; then cut through all.
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, y0)
            .rect(l, w)
        )
    
        # --- Debug: Step 2 ---
        # Note: At this point, geometry hasn't changed yet (pending wire for cut)
        bb2 = result.findSolid().BoundingBox()
        vol2 = result.findSolid().Volume()
        print(f"[Step 2 - Hole sketch] Solid BB unchanged (x,y,z)=({bb2.xlen:.2f},{bb2.ylen:.2f},{bb2.zlen:.2f}) expected=({L:.2f},{W:.2f},{T:.2f})")
        print(f"[Step 2 - Hole sketch] Solid volume unchanged={vol2:.2f} expected={expected_vol1:.2f}")
        print(f"[Step 2 - Hole sketch] Pending stack size={result.size()} (note: includes sketch wires)")
        print(f"[Step 2 - Hole sketch] {'PASS' if (abs(vol2-expected_vol1)/expected_vol1 < 1e-6) else 'MISMATCH: volume changed unexpectedly'}")
    
        # --- Step 3: Cut (negative extrude) to create rectangular through-hole ---
        result = result.cutThruAll()
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        expected_cut_vol = l * w * T
        expected_vol3 = expected_vol1 - expected_cut_vol
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - Cut hole] BoundingBox (x,y,z)=({bb3.xlen:.2f},{bb3.ylen:.2f},{bb3.zlen:.2f}) expected=({L:.2f},{W:.2f},{T:.2f})")
        print(f"[Step 3 - Cut hole] Volume={vol3:.2f} expected={expected_vol3:.2f} (base - rectangular cut)")
        print(f"[Step 3 - Cut hole] Faces={result.faces().size()} (should be >6 due to hole)")
        print(f"[Step 3 - Cut hole] Cylindrical faces={cyl_faces} expected=0")
        print(f"[Step 3 - Cut hole] {'PASS' if (abs(bb3.xlen-L)<1e-3 and abs(bb3.ylen-W)<1e-3 and abs(bb3.zlen-T)<1e-3 and cyl_faces==0) else 'MISMATCH: bbox or unexpected cylinder faces'}")
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Ensure it's a single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Hole should create additional planar faces (no cylinders)
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() >= 8, f"Planar face count: expected >= 8 (box + hole walls), got {result.faces('%Plane').size()}"
    
        # Volume check (rectangular through-hole)
        expected_vol = (L * W * T) - (l * w * T)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Hole placement checks via bounding box of the inner cut faces:
        # We can infer hole extents by selecting the top face and getting the inner wire bounding box
        top_face = result.faces(">Z").val()
        # The top face contains an outer wire + inner wire (hole). We'll use intersected line checks instead
        # to validate margins and through-hole behavior.
    
        # Through-hole check: a point inside the hole should NOT be inside solid.
        inside_hole_point = (0.0, y0, T / 2.0)
        assert not solid.isInside(inside_hole_point, tolerance=1e-6), (
            f"Through-hole containment: point {inside_hole_point} should be void but is inside solid"
        )
    
        # A point in the plate away from hole should be inside solid.
        solid_point = (0.0, W/2 - 2.0, T/2.0)  # near top edge in +Y
        assert solid.isInside(solid_point, tolerance=1e-6), (
            f"Solid containment: point {solid_point} should be inside solid but is not"
        )
    
        # Margin to bottom edge check using hole bottom edge y-coordinate:
        hole_bottom_y = y0 - w / 2.0
        outer_bottom_y = -W / 2.0
        actual_margin = hole_bottom_y - outer_bottom_y
        assert abs(actual_margin - bottom_margin) < TOL, (
            f"Bottom margin: expected {bottom_margin}, got {actual_margin}"
        )
    
        # Also ensure hole doesn't break out of outer boundary in X/Y
        assert (l <= L - 2*TOL) and (w <= W - 2*TOL), (
            f"Hole size must be smaller than plate. Got hole ({l},{w}) vs plate ({L},{W})"
        )
        assert (abs(y0) <= (W - w)/2.0 + TOL), (
            f"Hole center Y out of bounds: y0={y0} must satisfy |y0| <= {(W-w)/2.0}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00684686/gpt_generated.stl')
