import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        L = 80.0   # length (long dimension, shared edge direction)
        W = 40.0   # width (how far each slab extends from the joint)
        T = 3.0    # thickness (the thin extrusion / height of each rectangle)
    
        # Floor slab: lies flat in XY plane
        # Extends from y=0 to y=W, thickness from z=-T to z=0
        # Centered in X: from x=-L/2 to x=L/2
        floor_slab = (
            cq.Workplane("XY")
            .box(L, W, T, centered=(True, False, False))
            .translate((0, 0, -T))
        )
    
        # Wall slab: stands vertical in XZ plane
        # Extends from z=0 to z=W, thickness from y=0 to y=T
        # Centered in X: from x=-L/2 to x=L/2
        wall_slab = (
            cq.Workplane("XY")
            .box(L, T, W, centered=(True, False, False))
            .translate((0, 0, 0))
        )
    
        # Combine both slabs
        result = floor_slab.union(wall_slab)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00002221/gpt_generated.stl')
