# Rendering

`town still`, `town draft` and `town final` do two things: *build* the scene (Blender runs your script, on your computer) and
*render* it (Blender draws the pictures). Only the second one needs a good graphics card.

## On your own computer

Nothing to set up. A shot of 50 pictures takes about a minute as a draft on an M1 Pro, two to three times that as a final.
With enough memory `--jobs 2` does two shots at once. Without a graphics card use `--cpu`: small pictures, slowly, and the light looks a
little different. Good enough to check where things are.

## On another computer

A finished scene is one file with everything in it. The other computer needs Blender, and `ssh` has to work without a password.
Nothing else: no copy of this repository, no assets, no Python.

```sh
cp targets.example.toml targets.toml       # write your computer into it
town doctor                                # does it answer?
town final myfilm --on studio
```

The scenes go there with rsync, the pictures come back, captions and sound are added on your computer. This works the same with
a Mac under the desk and with a rented Linux machine with a graphics card. Two things to know about rented ones:

- The machine needs its graphics driver with Vulkan or OpenGL, or Blender draws with the processor. The log of a shot
  (`films/myfilm/out/logs`) says which card it found.
- You pay by the hour: switch it off yourself. This tool does not start or stop machines.

Different graphics cards draw very slightly different pictures. Render all of a final on the same kind.
