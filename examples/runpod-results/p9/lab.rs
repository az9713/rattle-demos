//! P9: three balls and a pillar on a floor. With `fight`, two blocks of other colors share a face.

use crate::tools::props::{at, paint, rgb};
use crate::tools::random::Random;
use optics::{Camera, Scene, Sun};

pub fn scene(width: u16, height: u16, fight: bool) -> Scene {
    let floor = paint(120, 140, 175);
    let (red, blue) = (paint(220, 24, 10), paint(20, 40, 220));
    let mirror = paint(250, 205, 130).gloss(255);
    let lamp = paint(130, 125, 140).gloss(135).glow(2, 1, 1);
    let mut things = vec![
        floor.block(-20000..20000, -800..0, -9000..9000),
        mirror.ball(at(1500, 1200, 1000), 1200),
        lamp.ball(at(5200, 800, 1800), 800),
        red.ball(at(-1500, 600, 2600), 600),
        blue.pillar(8500, 0..3500, 0, 500),
    ];
    if fight {
        // The tops of the two blocks are in the same plane, y = 1000, where they overlap.
        things.push(red.block(-6000..-4000, 0..1000, 0..2000));
        things.push(blue.block(-5000..-3000, 0..1000, 0..2000));
    }
    let sun = Sun {
        center: at(-30000, 15000, 7000),
        radius: 220,
        color: rgb(255, 150, 56),
    };
    let camera = Camera {
        eye: at(-3500, 1400, 19000),
        corner: at(-3900, 7000, -21500),
        right: at(17120, 0, 4100),
        down: at(0, -9900, 0),
    };
    Scene {
        things,
        sun,
        sky: rgb(60, 90, 140),
        camera,
        width,
        height,
        noise: Random(0).throws(),
    }
}
