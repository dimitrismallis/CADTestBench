import cadquery as cq

def create_cad() -> cq.Workplane:
    # Cube parameters
    cube_size = 0.747683

    # Prism parameters
    prism_leg = 0.498375
    prism_length = cube_size  # extrusion along Z

    # Create the cube, positioned at the origin
    cube = cq.Workplane("XY").box(cube_size, cube_size, cube_size, centered=(False, False, False))

    # Create the right triangle base for the prism in the XY plane at Z=0
    # Vertices: (0,0), (prism_leg,0), (0,prism_leg)
    prism_profile = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(prism_leg, 0)
        .lineTo(0, prism_leg)
        .close()
    )

    # Extrude the triangle along Z to make the prism
    prism = prism_profile.extrude(prism_length)

    # Move the prism so that its (0,0,0) corner touches the (cube_size, 0, 0) corner of the cube,
    # aligning its two legs with the +X and +Y edges of the cube
    prism = prism.translate((cube_size, 0, 0))

    # Combine both solids into one Workplane
    result = cube.union(prism)

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00017291/gpt_generated.stl')