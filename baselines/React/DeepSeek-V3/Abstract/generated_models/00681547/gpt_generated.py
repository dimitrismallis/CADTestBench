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
        # Create a sketch of a rectangle with top corners cut off with straight lines
        hex_sketch = (
            cq.Sketch()
            .rect(20, 10)  # Create base rectangle (width, height)
            .vertices(">Y")  # Select top two vertices (Y is vertical in sketch)
            .chamfer(4)  # Cut off corners with 4mm straight chamfer
        )
    
        # Extrude the sketch to create the tile
        tile = cq.Workplane("XY").placeSketch(hex_sketch).extrude(2)  # 2mm thickness
    
        return tile
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00681547/gpt_generated.stl')
