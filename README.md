<p align="right"><b>English</b> | <a href="README.ru.md">Русский</a></p>

# Math you can see

**Type a formula and it becomes a 3D landscape. Draw a maze in zeros and ones and the program finds the way out.**

![Rendered surfaces change shape as the wave, ripple and bell formulas get new parameters; then a route crosses a hilly surface and a red line solves a maze](docs/images/demo.gif)

A teaching project for school and first-year students: three short lessons in Blender where a few lines of Python turn abstract maths into something you can walk around. All the pictures are rendered by the project's own scripts.

## Three lessons

1. **A surface from a formula.** `z = f(x, y)` becomes hills and valleys, coloured by height. [act1_surface.py](examples/standalone/act1_surface.py)
2. **A maze from a table.** A grid of 0 and 1 becomes walls and corridors. [act2_labyrinth.py](examples/standalone/act2_labyrinth.py)
3. **The way out.** Breadth-first search finds the route and draws it. [act3_pathfinding.py](examples/standalone/act3_pathfinding.py)

## Try it

You need [Blender](https://www.blender.org/download/) 4.x or 5.x. Nothing else to install.

- **Just look:** open `FunctionVisualizer_Wave.blend` (or Ripple, Gaussian, Saddle).
- **Run a lesson:** in Blender open the *Scripting* tab, open one of the three files above and press *Run Script*. Change a number and run it again.

The maths is separate from Blender, so the tests need only Python 3.10+:

```
python -m unittest discover -s tests
```

## What is interesting inside

- **Maths apart from graphics.** Formulas and path search know nothing about Blender, so 22 tests check them without it.
- **Paths over hills.** Besides the maze, Dijkstra and A* look for a route across a surface, where length, slope and forbidden zones all cost something: [scripts/pathfinding](scripts/pathfinding).
- **Pictures in one batch.** [batch_render.py](scripts/batch_render.py) renders the whole set with different parameters, so shapes can be compared side by side.

## Limits

- The lessons and code comments are in Russian.
- `docs/metodichka/old` and `old` hold earlier drafts of the teaching guide.
