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
        # U-shape overall footprint
        outer_w = 80.0   # X length
        outer_d = 50.0   # Y depth
        height  = 30.0   # Z extrusion height
    
        # U-shape wall thickness and bottom bar thickness
        wall_t = 10.0    # side leg thickness (in X)
        bottom_t = 12.0  # bottom bar thickness (in Y)
    
        # Square block parameters
        sq = 18.0        # square size
        overlap = 4.0    # how much the squares overlap into the U corners
    
        # --- Derived dimensions for inner cutout (opens at the top) ---
        inner_w = outer_w - 2.0 * wall_t
        inner_d = outer_d - bottom_t
    
        if inner_w <= 0 or inner_d <= 0:
            raise ValueError("Invalid parameters: inner cutout dimensions must be positive.")
    
        # --- Create U-shape (outer rect minus shifted inner rect) on XY, extrude +Z ---
        # Outer rectangle centered at origin spans:
        # x in [-outer_w/2, +outer_w/2], y in [-outer_d/2, +outer_d/2]
        # Inner cutout rectangle is centered so its TOP aligns with the outer top edge,
        # leaving bottom_t material at the bottom.
        inner_center_y = (bottom_t / 2.0) - (outer_d / 2.0)
    
        u_solid = (
            cq.Workplane("XY")
            .rect(outer_w, outer_d)
            .rect(inner_w, inner_d, forConstruction=False)
            # Move the inner rect up/down by re-drawing it at the offset using a separate sketch step:
        )
    
        # The easiest robust approach: build as outer extrusion then cut inner pocket.
        base = cq.Workplane("XY").rect(outer_w, outer_d).extrude(height)
    
        u_shape = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, inner_center_y)
            .rect(inner_w, inner_d)
            .cutBlind(-height)  # cut all the way down to create the U opening
        )
    
        # --- Add two overlapping square extrusions from the bottom face ---
        # Place squares so they sit near the lower left/right outer corners and overlap inward by 'overlap'.
        # Outer lower-left corner is at (-outer_w/2, -outer_d/2).
        # Center of square that overlaps inward by 'overlap' along both X and Y:
        left_center = (
            -outer_w / 2.0 + sq / 2.0 - overlap,
            -outer_d / 2.0 + sq / 2.0 - overlap,
        )
        right_center = (
            outer_w / 2.0 - sq / 2.0 + overlap,
            -outer_d / 2.0 + sq / 2.0 - overlap,
        )
    
        result = (
            u_shape
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .pushPoints([left_center, right_center])
            .rect(sq, sq)
            .extrude(height)  # same extent as original U-shape
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00300037/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00300037/gpt_generated.step')
