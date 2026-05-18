root = op("/project1")

old = root.op("ai_heart_pulse")
if old is not None:
    old.destroy()

comp = root.create(baseCOMP, "ai_heart_pulse")
comp.nodeX = 120
comp.nodeY = 120
comp.color = (0.55, 0.04, 0.06)

readme = comp.create(textDAT, "README")
readme.nodeX = -500
readme.nodeY = 260
readme.text = """AI Heart Pulse

Realtime GLSL heart-beat visual built by cli-anything.

Open /project1/ai_heart_pulse/OUT and turn on its viewer.
The pulse is driven by absTime.seconds through heart_render.par.vec0valuex.

Key nodes:
- heart_shader_pixel: GLSL source for the heart, veins, glow, particles, and ECG line.
- resolution_seed: black Constant TOP that gives GLSL TOP a stable render size.
- heart_render: 1920x1080 render TOP.
- OUT: final TOP output.
"""

seed = comp.create(constantTOP, "resolution_seed")
seed.nodeX = -360
seed.nodeY = -80
seed.par.outputresolution = "custom"
seed.par.resolutionw = 1920
seed.par.resolutionh = 1080
seed.par.resmult = False
seed.par.colorr = 0
seed.par.colorg = 0
seed.par.colorb = 0
seed.par.alpha = 1

shader = comp.create(glslTOP, "heart_render")
shader.nodeX = -100
shader.nodeY = 80

pixel_dat = op(shader.par.pixeldat.eval())
pixel_dat.nodeX = -360
pixel_dat.nodeY = 80
pixel_dat.name = "heart_shader_pixel"
shader.par.pixeldat = pixel_dat
pixel_dat.text = r"""
// High quality procedural beating heart for TouchDesigner GLSL TOP.
// Driven by uParams.x = absTime.seconds.

out vec4 fragColor;
uniform vec4 uParams;

float hash11(float p)
{
    p = fract(p * 0.1031);
    p *= p + 33.33;
    p *= p + p;
    return fract(p);
}

vec2 hash21(float p)
{
    return fract(sin(vec2(p * 127.1, p * 311.7)) * 43758.5453123);
}

float noise(vec2 p)
{
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    float a = hash11(dot(i, vec2(1.0, 57.0)));
    float b = hash11(dot(i + vec2(1.0, 0.0), vec2(1.0, 57.0)));
    float c = hash11(dot(i + vec2(0.0, 1.0), vec2(1.0, 57.0)));
    float d = hash11(dot(i + vec2(1.0, 1.0), vec2(1.0, 57.0)));
    return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

float fbm(vec2 p)
{
    float v = 0.0;
    float a = 0.5;
    for (int i = 0; i < 5; i++)
    {
        v += a * noise(p);
        p = mat2(1.62, 1.18, -1.18, 1.62) * p + 11.7;
        a *= 0.52;
    }
    return v;
}

float heartField(vec2 p)
{
    p.y += 0.14;
    float x = p.x;
    float y = p.y;
    float a = x * x + y * y - 1.0;
    return a * a * a - x * x * y * y * y;
}

float pulseAt(float t)
{
    float ph = fract(t * 1.18);
    float a = exp(-ph * ph * 95.0);
    float b = exp(-(ph - 0.18) * (ph - 0.18) * 175.0);
    float c = -0.20 * exp(-(ph - 0.36) * (ph - 0.36) * 70.0);
    return clamp(a + 0.62 * b + c, 0.0, 1.4);
}

float line(vec2 p, vec2 a, vec2 b, float width)
{
    vec2 pa = p - a;
    vec2 ba = b - a;
    float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0);
    return exp(-pow(length(pa - ba * h) / width, 2.0));
}

vec3 filmic(vec3 c)
{
    c = max(c, vec3(0.0));
    c = c * (1.0 + c / 2.2) / (1.0 + c);
    return pow(c, vec3(0.4545));
}

void main()
{
    vec2 uv = vUV.st;
    float t = uParams.x;
    float beat = pulseAt(t);
    float aspect = 16.0 / 9.0;

    vec2 p = (uv - 0.5) * vec2(aspect, 1.0) * 2.72;
    p.y -= 0.04;

    float throb = 1.0 + 0.075 * beat + 0.012 * sin(t * 7.0);
    vec2 hp = p / throb;
    hp.x += 0.025 * sin(t * 2.1 + hp.y * 3.0);

    float hf = heartField(hp);
    float inside = 1.0 - smoothstep(-0.012, 0.028, hf);
    float edge = exp(-abs(hf) * 7.2);
    float outerGlow = exp(-abs(hf) * (1.65 - 0.55 * beat));

    float tissue = fbm(hp * 5.0 + vec2(t * 0.08, -t * 0.05));
    float fibers = 0.5 + 0.5 * sin((hp.y * 10.0 + hp.x * 5.5) + 1.8 * fbm(hp * 9.0) + t * 0.8);
    vec3 heartDark = vec3(0.18, 0.006, 0.012);
    vec3 heartMid = vec3(0.72, 0.025, 0.045);
    vec3 heartHot = vec3(1.45, 0.12, 0.11);
    vec3 body = mix(heartDark, heartMid, 0.45 + 0.45 * tissue);
    body += heartHot * pow(max(0.0, 1.0 - length(hp - vec2(-0.20, 0.23)) * 1.8), 3.0) * 0.38;
    body += vec3(0.42, 0.015, 0.01) * fibers * 0.22;
    body *= 0.88 + 0.35 * beat;

    float artery = 0.0;
    artery += line(hp, vec2(-0.06, 0.66), vec2(-0.22, 0.22), 0.030);
    artery += line(hp, vec2(-0.20, 0.24), vec2(-0.45, -0.15), 0.018);
    artery += line(hp, vec2(-0.18, 0.18), vec2(0.05, -0.25), 0.014);
    artery += line(hp, vec2(0.11, 0.60), vec2(0.31, 0.10), 0.024);
    artery += line(hp, vec2(0.30, 0.10), vec2(0.11, -0.33), 0.016);
    artery += line(hp, vec2(0.24, -0.02), vec2(0.48, -0.23), 0.012);
    artery += 0.18 * sin((hp.x + hp.y) * 38.0 + t * 6.0) * inside;
    artery = clamp(artery, 0.0, 1.0) * inside;

    vec3 color = vec3(0.010, 0.006, 0.013);
    float vignette = smoothstep(1.25, 0.16, length((uv - 0.5) * vec2(aspect, 1.0)));
    float bgNoise = fbm(uv * vec2(16.0, 9.0) + t * 0.035);
    color += vec3(0.030, 0.010, 0.018) * vignette;
    color += vec3(0.025, 0.004, 0.010) * bgNoise;

    float halo = exp(-length(p) * (1.9 - 0.22 * beat));
    color += vec3(0.45, 0.025, 0.04) * halo * (0.28 + 0.42 * beat);
    color += vec3(1.55, 0.10, 0.12) * outerGlow * (0.045 + 0.17 * beat);
    color = mix(color, body, inside);
    color += vec3(1.7, 0.13, 0.11) * edge * 0.24;
    color += vec3(1.0, 0.035, 0.025) * artery * (0.32 + 0.65 * beat);

    for (int i = 0; i < 42; i++)
    {
        float fi = float(i);
        vec2 r = hash21(fi + 4.0);
        float a = r.x * 6.2831853 + 0.18 * sin(t * 0.4 + fi);
        float rad = mix(0.75, 1.85, r.y) + 0.22 * fract(t * 0.18 + r.x);
        vec2 sp = vec2(cos(a), sin(a)) * rad;
        sp.x *= 0.78;
        float d = length(p - sp);
        float tw = 0.45 + 0.55 * sin(t * (1.0 + r.x * 2.5) + fi * 7.1);
        color += vec3(1.0, 0.07, 0.06) * exp(-d * d * 360.0) * tw * (0.20 + 0.45 * beat);
    }

    float y = uv.y;
    float x = uv.x;
    float sweep = fract(t * 0.34);
    float ecg = 0.075 + 0.020 * sin(x * 38.0);
    ecg += 0.16 * exp(-pow((fract(x * 1.22 - t * 0.34) - 0.08) / 0.020, 2.0));
    ecg -= 0.08 * exp(-pow((fract(x * 1.22 - t * 0.34) - 0.13) / 0.018, 2.0));
    ecg += 0.11 * exp(-pow((fract(x * 1.22 - t * 0.34) - 0.18) / 0.030, 2.0));
    float ecgLine = exp(-pow((y - ecg) / 0.0038, 2.0));
    float scanHead = exp(-pow((x - sweep) / 0.030, 2.0));
    color += vec3(1.0, 0.05, 0.04) * ecgLine * (0.30 + scanHead);

    float scan = 0.965 + 0.035 * sin(uv.y * 1080.0 * 3.14159);
    color *= scan;
    color *= 0.85 + 0.30 * vignette;

    fragColor = TDOutputSwizzle(vec4(filmic(color), 1.0));
}
"""

shader.par.glslversion = "glsl430"
shader.inputConnectors[0].connect(seed)
shader.par.outputresolution = "useinput"
shader.par.resolutionw = 1920
shader.par.resolutionh = 1080
shader.par.resmult = False
shader.par.vec = 1
shader.par.vec0name = "uParams"
shader.par.vec0valuex.expr = "absTime.seconds"
shader.par.vec0valuex.mode = ParMode.EXPRESSION
shader.par.vec0valuey = 0
shader.par.vec0valuez = 0
shader.par.vec0valuew = 0

out_node = comp.create(nullTOP, "OUT")
out_node.nodeX = 170
out_node.nodeY = 80
out_node.inputConnectors[0].connect(shader)
out_node.viewer = True
out_node.display = True

try:
    out_node.par.viewer = True
except Exception:
    pass

try:
    comp.viewer = True
except Exception:
    pass

print("Created realtime beating heart network: /project1/ai_heart_pulse/OUT")
