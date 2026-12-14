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
        # --- Parameters (mm) ---
        pipe_length = 60.0
    
        pipe_od = 20.0           # outside diameter of the pipe section
        pipe_id = 16.0           # inside diameter (through bore)
    
        flange_od = 34.0         # outside diameter of flange (thin ring)
        flange_thk = 1.5         # flange thickness (very thin)
    
        # Basic parameter validation (not geometry assertions)
        assert pipe_id < pipe_od, "pipe_id must be smaller than pipe_od"
        assert pipe_od < flange_od, "pipe_od must be smaller than flange_od"
        assert flange_thk > 0 and pipe_length > 0, "lengths must be positive"
    
        r_id = pipe_id / 2.0
        r_pipe = pipe_od / 2.0
        r_flange = flange_od / 2.0
    
        # --- Step 1: Pipe body as an annulus extruded up from XY ---
        # "positive extrusion for the inner circle and a negative extrusion for the outer circle"
        # Interpreting as: create outer circle (positive) and subtract inner circle (negative) to make hollow wall.
        pipe = (
            cq.Workplane("XY")
            .circle(r_pipe)                 # positive outer boundary for pipe wall
            .circle(r_id)                   # inner boundary (CadQuery turns this into a hole in the face)
            .extrude(pipe_length)           # pipe extends 0..pipe_length in +Z
        )
    
        # --- Step 2: Thin flange at one end (at Z=0 end) ---
        flange = (
            cq.Workplane("XY")
            .circle(r_flange)               # positive outer boundary for flange
            .circle(r_id)                   # same through-bore as pipe ID
            .extrude(flange_thk)            # thin flange from 0..flange_thk in +Z
        )
    
        result = pipe.union(flange)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size checks
        exp_x = flange_od
        exp_y = flange_od
        exp_z = pipe_length  # flange is within 0..flange_thk, pipe already reaches pipe_length
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z: expected {exp_z}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - pipe_length) < TOL, f"Z max: expected {pipe_length}, got {bb.zmax}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: should include (at least) the bore cylinder and the two outer cylinders
        # - inner bore cylinder (radius r_id) across full length
        # - pipe outer cylinder (radius r_pipe) for Z in [flange_thk, pipe_length]
        # - flange outer cylinder (radius r_flange) for Z in [0, flange_thk]
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 3, f"Cylindrical faces: expected at least 3 (bore + two ODs), got {cyl_faces}"
    
        # Planar faces: at least bottom annulus, top annulus, and flange top annulus shoulder
        pln_faces = result.faces("%Plane").size()
        assert pln_faces >= 3, f"Planar faces: expected at least 3, got {pln_faces}"
    
        # Volume check (analytic):
        # Pipe wall volume: pi*(r_pipe^2 - r_id^2)*pipe_length
        # Flange "extra" volume beyond pipe OD for thickness flange_thk:
        #   pi*(r_flange^2 - r_pipe^2)*flange_thk
        exp_vol = (
            math.pi * (r_pipe**2 - r_id**2) * pipe_length
            + math.pi * (r_flange**2 - r_pipe**2) * flange_thk
        )
        got_vol = solid.Volume()
        # Use relative tolerance because volumes can vary slightly due to kernel tolerances
        rel_err = abs(got_vol - exp_vol) / exp_vol
        assert rel_err < 0.005, f"Volume: expected {exp_vol:.3f}, got {got_vol:.3f} (rel err {rel_err:.4%})"
    
        # Centering/symmetry checks: part is centered on X/Y, and COM is on axis (x≈0,y≈0)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < 1e-6, f"Center of mass Y: expected ~0, got {com.y}"
        # z COM should be between 0 and pipe_length
        assert -TOL <= com.z <= pipe_length + TOL, f"Center of mass Z: expected within [0,{pipe_length}], got {com.z}"
    
        # Quick sanity: points that should be void vs solid
        # - On axis: should be void (inside the bore)
        assert not solid.isInside((0, 0, pipe_length / 2.0), tolerance=1e-6), \
            "Bore check: expected axis point to be NOT inside solid, but it is inside"
        # - In pipe wall region: should be solid
        mid_r = (r_id + r_pipe) / 2.0
        assert solid.isInside((mid_r, 0, pipe_length / 2.0), tolerance=1e-6), \
            "Pipe wall check: expected mid-wall point to be inside solid, but it is not"
        # - In flange ring outside pipe OD near bottom: should be solid
        flange_r = (r_pipe + r_flange) / 2.0
        assert solid.isInside((flange_r, 0, flange_thk / 2.0), tolerance=1e-6), \
            "Flange ring check: expected flange ring point to be inside solid, but it is not"
        # - Outside everything: should be void
        assert not solid.isInside((r_flange + 1.0, 0, flange_thk / 2.0), tolerance=1e-6), \
            "Outside check: expected outside point to be NOT inside solid, but it is inside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00039012/gpt_generated.stl')
