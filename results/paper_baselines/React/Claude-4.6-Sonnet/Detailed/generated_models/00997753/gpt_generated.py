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
        # Parameters
        outer_size = 1.5
        outer_fillet = 0.157235
        height = 0.655147
        inner_size = 1.44759
        inner_fillet = 0.13103
    
        # Start with workplane offset by half height so the model is centered vertically
        # Step 1: Create outer square with rounded corners using Sketch API
        outer_sketch = (
            cq.Sketch()
            .rect(outer_size, outer_size)
            .vertices()
            .fillet(outer_fillet)
        )
    
        # Extrude the outer sketch starting from -height/2 so it's centered at Z=0
        result = (
            cq.Workplane(cq.Plane(origin=(0, 0, -height/2), xDir=(1,0,0), normal=(0,0,1)))
            .placeSketch(outer_sketch)
            .extrude(height)
        )
    
        # Step 2: Create inner square with rounded corners using Sketch API
        inner_sketch = (
            cq.Sketch()
            .rect(inner_size, inner_size)
            .vertices()
            .fillet(inner_fillet)
        )
    
        # Cut the inner sketch from the top face
        result = (
            result
            .faces(">Z")
            .workplane()
            .placeSketch(inner_sketch)
            .cutBlind(height)
        )
    
        # Ensure we return a proper Workplane with the solid
        final = cq.Workplane("XY").add(result.findSolid())
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00997753/gpt_generated.stl')
