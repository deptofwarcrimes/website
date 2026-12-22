struct Params { time: f32 };
@group(0) @binding(0) var<uniform> params: Params;
@fragment fn fs_main(@location(0) uv: vec2f) -> @location(0) vec4f {
  let t = params.time * 0.22;
  let a = sin(uv.x * 48.0 + uv.y * 19.0 + t) * sin(uv.y * 65.0 - uv.x * 11.0 - t * 0.7);
  let b = sin(uv.x * 89.0 - uv.y * 31.0 - t * 0.9);
  let light = 0.018 * a + 0.009 * b;
  return vec4f(vec3f(0.035, 0.14, 0.19) + vec3f(light * 0.55, light, light * 1.1), 1.0);
}
